# coding: utf-8
from debug_utils import LOG_NOTE, LOG_CURRENT_EXCEPTION

KEY = 'local.settings_demo'
DEFAULTS = dict(enabled=True, opacity=80, style=0, color='FFFFFF', showText=True)
settings = DEFAULTS.copy()
_registered = False


def changed(linkage, values):
    if linkage != KEY:
        return
    try:
        new = settings.copy()
        new.update((k, values[k]) for k in DEFAULTS if k in values)
        new['opacity'] = max(0, min(100, int(new['opacity'])))
        new['style'] = max(0, min(1, int(new['style'])))
        new['color'] = '%06X' % (int(str(new['color']).lstrip('#'), 16) & 0xffffff)
        settings.update(new)
        LOG_NOTE('[settings_demo] enabled=%s opacity=%s' % (settings['enabled'], settings['opacity']))
    except Exception:
        LOG_CURRENT_EXCEPTION()


def init():
    global _registered
    if _registered:
        return
    try:
        from gui.modsSettingsApi import g_modsSettingsApi as api, templates as t
        template = dict(modDisplayName='settings_demo', settingsVersion=2, enabled=True,
            column1=[t.createSlider('Opacity (%)', 'opacity', DEFAULTS['opacity'], 0, 100, 1),
                     t.createCheckbox('Show text', 'showText', DEFAULTS['showText'])],
            column2=[t.createDropdown('Style', 'style', ['Compact', 'Full'], DEFAULTS['style']),
                     t.createColorChoice('Color', 'color', DEFAULTS['color'])])
        # Version 1 used 'alpha' for opacity. Read it before registration
        # because a higher settingsVersion replaces the stored defaults.
        previous = None
        if api.getModSettings(KEY, template) is None:
            previous = api.getModSettings(KEY, dict(settingsVersion=1))
        saved = api.setModTemplate(KEY, template, changed)
        if saved is None:
            LOG_NOTE('[settings_demo] registration failed')
            return
        _registered = True
        if previous:
            merged = dict(saved)
            for name in DEFAULTS:
                if name in previous:
                    merged[name] = previous[name]
            if 'alpha' in previous and 'opacity' not in previous:
                merged['opacity'] = previous['alpha']
            changed(KEY, merged)
            api.updateModSettings(KEY, settings.copy())
        else:
            changed(KEY, saved)
    except ImportError:
        LOG_NOTE('[settings_demo] install ModsList API and ModsSettings API, using defaults')
    except Exception:
        LOG_CURRENT_EXCEPTION()


def fini():
    # Registration lasts for the lifetime of this module.
    pass
