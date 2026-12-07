from panda3d.core import *
from direct.directnotify import DirectNotifyGlobal
from toontown.battle.BattleProps import globalPropPool
from toontown.battle.BattleSounds import globalBattleSoundCache
from toontown.battle import MovieUtil
import json

# Loads custom gag models and sounds from a JSON manifest, e.g.:
#   gag-mod-manifest /mods/squirt/gagmod.json
# Relative paths in the manifest are resolved against the manifest's directory.
# Callers that opt in (e.g. MovieSquirt) get the modded asset, while every other
# user of the same prop key or sound file keeps the original.
notify = DirectNotifyGlobal.directNotify.newCategory('GagMods')
ModPrefix = 'mod:'
# Nodes the movie code looks up on these props; a modded prop without them would crash the battle.
RequiredNodes = {'water-gun': ('**/joint_nozzle',),
 'bottle': ('**/joint_toSpray',),
 'firehose': ('**/joint_water_stream',),
 'hydrant': ('**/base',)}
_manifest = None


def _loadManifest():
    global _manifest
    if _manifest is not None:
        return _manifest
    _manifest = {'props': {}, 'sounds': {}}
    manifestPath = ConfigVariableString('gag-mod-manifest', '').getValue()
    if not manifestPath:
        return _manifest
    vfs = VirtualFileSystem.getGlobalPtr()
    manifestFile = Filename(manifestPath)
    manifestFile.makeAbsolute()
    if not vfs.exists(manifestFile):
        notify.warning('Gag mod manifest %s not found!' % manifestPath)
        return _manifest
    try:
        data = json.loads(vfs.readFile(manifestFile, True))
    except ValueError, e:
        notify.warning('Could not parse gag mod manifest %s: %s' % (manifestPath, e))
        return _manifest

    manifestDir = manifestFile.getDirname()

    def resolve(path):
        filename = Filename(path)
        if not filename.isFullyQualified():
            filename = Filename(manifestDir, path)
        return filename.getFullpath()

    for name, entry in data.get('props', {}).items():
        if not globalPropPool.hasProp(name):
            notify.warning('Modded prop %s is not a known prop, skipping.' % name)
            continue
        if 'model' not in entry:
            notify.warning('Modded prop %s has no model, skipping.' % name)
            continue
        if globalPropPool.getPropType(name) == 'actor' and 'anim' not in entry:
            # The movie code plays an animation on this prop, so a static model would crash the battle.
            notify.warning('Modded prop %s replaces an animated prop and needs an anim, skipping.' % name)
            continue
        modName = ModPrefix + name
        animPath = resolve(entry['anim']) if 'anim' in entry else None
        globalPropPool.registerProp(modName, resolve(entry['model']), animPath, animName=name, variant=name)
        _manifest['props'][name] = entry

    for name, path in data.get('sounds', {}).items():
        _manifest['sounds'][name] = resolve(path)

    notify.info('Loaded gag mod %s: %d props, %d sounds.' % (manifestPath, len(_manifest['props']), len(_manifest['sounds'])))
    return _manifest


def getProp(name):
    props = _loadManifest()['props']
    entry = props.get(name)
    if entry is None:
        return globalPropPool.getProp(name)
    prop = globalPropPool.getProp(ModPrefix + name)
    missing = [node for node in RequiredNodes.get(name, ()) if prop.find(node).isEmpty()]
    if missing:
        notify.warning('Modded prop %s is missing %s, using the original.' % (name, ', '.join(missing)))
        del props[name]
        MovieUtil.removeProp(prop)
        return globalPropPool.getProp(name)
    _applyOffset(prop, entry)
    return prop


def _applyOffset(prop, entry):
    # Applied to the prop's children so the movie code can still set the root's
    # pos/hpr/scale without wiping out the mod's adjustments.
    if 'pos' not in entry and 'hpr' not in entry and 'scale' not in entry:
        return
    scale = entry.get('scale', 1.0)
    if not isinstance(scale, (list, tuple)):
        scale = (scale, scale, scale)
    offset = TransformState.makePosHprScale(Vec3(*entry.get('pos', (0, 0, 0))), Vec3(*entry.get('hpr', (0, 0, 0))), Vec3(*scale))
    for child in prop.getChildren():
        child.setTransform(offset.compose(child.getTransform()))


def getSound(name):
    path = _loadManifest()['sounds'].get(name)
    if path is not None and globalBattleSoundCache.isValid:
        if VirtualFileSystem.getGlobalPtr().exists(Filename(path)):
            return globalBattleSoundCache.mgr.getSound(path)
        notify.warning('Modded sound %s not found, using %s.' % (path, name))
    return globalBattleSoundCache.getSound(name)
