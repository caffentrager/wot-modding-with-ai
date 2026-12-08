# -*- coding: utf-8 -*-
# Copyright (c) 2026 cowboy0416 - MIT License (see LICENSE)
# Minimal WoT client mod (Python 2.7). The game calls init() when it loads the mod.
from debug_utils import LOG_NOTE, LOG_CURRENT_EXCEPTION

MOD_NAME = 'HelloWorld'


def init():
    try:
        LOG_NOTE('[%s] loaded' % MOD_NAME)  # appears in python.log in the game folder
    except Exception:
        LOG_CURRENT_EXCEPTION()


def fini():
    pass
