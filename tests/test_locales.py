"""Every language has the error texts and the setting names the code asks for."""
import ast
import re
import unittest

from models.settings import ChatSettingsJson, UserSettingsJson
from test_stage1 import ROOT
from utils.tips import TIPS


def button_mapping() -> dict[str, str]:
    tree = ast.parse((ROOT / 'handlers/settings.py').read_text())
    return next(ast.literal_eval(n.value) for n in tree.body
                if isinstance(n, ast.Assign) and n.targets[0].id == 'BUTTON_MAPPING')


class LocaleTests(unittest.TestCase):
    def test_required_keys(self):
        needed = set(re.findall(r'"(error-[a-z-]+[a-z])"', (ROOT / 'utils/error_messages.py').read_text()))
        self.assertIn('error-nsfw-sponsor-only', needed)
        mapping = button_mapping()
        user, chat = UserSettingsJson(), ChatSettingsJson()
        groups = [user.profile, chat.profile, *(getattr(user.services, s) for s in type(user.services).model_fields)]
        switches = {k for g in groups for k in type(g).model_fields if isinstance(getattr(g, k), bool)}
        needed |= {'btn-' + mapping.get(k, k.replace('_', '-')) for k in switches}
        needed |= {f'tip-{tip.name}' for tip in TIPS} | {'inline-help', 'inline-rules', 'inline-btn-help', 'inline-btn-nothing', 'tips-btn-off', 'tips-btn-share', 'tips-off', 'desc-tips'}
        for file in ('utils/playlist_follow.py', 'tasks/playlist_watch.py', 'handlers/playlists.py', 'handlers/settings.py'):
            needed |= set(re.findall(r'"((?:btn-playlist-)?watch(?:es|-[a-z-]+))"', (ROOT / file).read_text()))
        self.assertLessEqual({'btn-playlist-watches', 'watch-new', 'watch-limit-free'}, needed)
        for path in (ROOT / 'locales').glob('*/settings.ftl'):
            self.assertRegex(path.read_text(), r'(?m)^watch-add = ➕ ', path)  # how its replies are recognised
        for path in sorted((ROOT / 'locales').glob('*/')):
            if path.is_dir():
                text = '\n'.join(f.read_text() for f in path.glob('*.ftl'))
                self.assertEqual(needed - set(re.findall(r'(?m)^([a-z][\w-]*) =', text)), set(), path.name)
