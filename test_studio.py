import tempfile, unittest
from pathlib import Path
from studio import game_command, sha, GAMES
class Tests(unittest.TestCase):
    def test_three_games(self): self.assertEqual(len(GAMES),3)
    def test_stk(self):
        cmd,_=game_command('supertuxkart',Path('/tmp'),42,60,'/tmp'); self.assertIn('--demo-mode=1',cmd); self.assertNotIn('--no-graphics',cmd)
    def test_xonotic(self):
        cmd,_=game_command('xonotic',Path('/tmp'),42,60,'/tmp/Xonotic'); self.assertEqual(cmd[cmd.index('+sv_public')+1],'0'); self.assertIn('+bot_number',cmd)
    def test_luanti(self):
        with tempfile.TemporaryDirectory() as d:
            cmd,_=game_command('luanti',Path(d),42,60,'/tmp'); self.assertIn('--go',cmd); self.assertTrue((Path(d)/'.minetest/worlds/studio/worldmods/studio_demo/init.lua').exists())
    def test_sha(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'test'; f.write_bytes(b'abc'); self.assertEqual(sha(f),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')
if __name__=='__main__': unittest.main()
