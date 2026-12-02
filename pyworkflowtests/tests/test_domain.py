#!/usr/bin/env python
# **************************************************************************
# *
# * Authors:     J.M. De la Rosa Trevin (delarosatrevin@scilifelab.se) [1]
# *
# * [1] SciLifeLab, Stockholm University
# *
# * This program is free software: you can redistribute it and/or modify
# * it under the terms of the GNU General Public License as published by
# * the Free Software Foundation, either version 3 of the License, or
# * (at your option) any later version.
# *
# * This program is distributed in the hope that it will be useful,
# * but WITHOUT ANY WARRANTY; without even the implied warranty of
# * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# * GNU General Public License for more details.
# *
# * You should have received a copy of the GNU General Public License
# * along with this program.  If not, see <https://www.gnu.org/licenses/>.
# *
# *  All comments concerning this program package may be sent to the
# *  e-mail address 'scipion@cnb.csic.es'
# *
# **************************************************************************

import pyworkflowtests.objects as objectsMod
from pyworkflowtests import Domain


def test_objects():
    """ Test that all objects are properly discovered. """
    objects = Domain.getObjects()
    for k in dir(objectsMod):
        v = getattr(objectsMod, k)
        if isinstance(v, objectsMod.MockObject):
            assert objects[k] == v


def test_viewers():
    pass


def test_wizards():
    pass


def test_reloadingAPluginNeverLoopsForEver(tmp_path, monkeypatch):
    """ A plugin reinstalled while imported: a module that cannot be reloaded any more (its file is gone) is
    dropped from sys.modules instead of being tried for ever; the others are reloaded. """
    import importlib
    import sys

    from pyworkflow.plugin import Domain as BaseDomain

    package = tmp_path / "fakeplugin"
    package.mkdir()
    (package / "__init__.py").write_text("")
    (package / "good.py").write_text("VALUE = 1\n")
    (package / "gone.py").write_text("VALUE = 1\n")
    monkeypatch.syspath_prepend(str(tmp_path))
    good = importlib.import_module("fakeplugin.good")
    gone = importlib.import_module("fakeplugin.gone")
    # Another size: written in the same second, the same size would be read back from its cached .pyc
    (package / "good.py").write_text("VALUE = 2  # changed\n")
    (package / "gone.py").unlink()
    try:
        assert BaseDomain._reloadModules([gone, good]) == ["fakeplugin.gone"]
        assert good.VALUE == 2
        assert "fakeplugin.gone" not in sys.modules
    finally:
        for name in ("fakeplugin", "fakeplugin.good", "fakeplugin.gone"):
            sys.modules.pop(name, None)
