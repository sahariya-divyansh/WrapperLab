import tempfile
import unittest
import shutil
from pathlib import Path
from unittest.mock import patch
import wave
import numpy as np
from wrapperlab.bench import measure, decide, train, decode, read_edge, fingerprint
from wrapperlab.settings import COMMANDS, LENGTH
from wrapperlab.phantom import render, corpus, save_video
from wrapperlab.__main__ import demo_model, stimuli, enrol, load_pair


class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.signal=corpus()[2,0]
        cls.bank=demo_model(2)
        cls.pair=list(render(cls.signal,1200))

    def test_fixture_positive(self):
        self.assertEqual(decide(measure(*self.pair),self.bank)['decision'],'yes')

    def test_nulls(self):
        for mode in ['locked','common','blank','rigid','weak']:
            with self.subTest(mode=mode):
                item=measure(*render(self.signal,1200,mode))
                self.assertNotEqual(item['gate'],'pass')
                self.assertEqual(decide(item,self.bank)['decision'],'unsure')

    def test_mismatch(self):
        other=list(render(corpus()[2,1],11200))[1]
        self.assertEqual(measure(self.pair[0],other)['gate'],'playback mismatch')

    def test_symmetry(self):
        a=np.array([[1.,0,0],[0,1,0]])
        self.assertEqual(round(fingerprint(a,a[::-1])[2]),1)
        self.assertLess(fingerprint(a,a)[2],0)
        self.assertAlmostEqual(fingerprint(a,a[::-1]*4)[2],1,places=6)

    def test_degenerate(self):
        for array in [np.zeros((LENGTH,3,8)),np.full((LENGTH,3,8),np.nan),np.zeros((10,3,8))]:
            with self.assertRaises(ValueError):
                read_edge(array)
        with self.assertRaises(ValueError):
            train([('yes',measure(*self.pair))])
        with self.assertRaises(ValueError):
            decide(measure(*self.pair),np.zeros(10))

    def test_abstains_on_tie(self):
        item=measure(*self.pair)
        bank=np.tile(item['adaptive'],(10,1))
        self.assertEqual(decide(item,bank)['decision'],'unsure')

    def test_playback(self):
        with tempfile.TemporaryDirectory() as d:
            dst=Path(d)/'play'
            stimuli('rms',dst)
            self.assertEqual(len(list(dst.glob('*.wav'))),15)
            with wave.open(str(dst/'silence.wav')) as f:
                self.assertEqual(f.getnframes(),20000)
                a=np.frombuffer(f.readframes(20000),dtype='<i2')
                self.assertTrue(a[:4000].any())
                self.assertFalse(a[4000:].any())

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'enroll.csv'
            path.write_text('word,ab,ba\n'+''.join(f'{w},{w}1.mkv,{w}2.mkv\n' for w in COMMANDS))
            trials=[measure(*render(x,j)) for j,x in enumerate(corpus()[2,:10])]
            with patch('wrapperlab.__main__.load_pair',side_effect=trials):
                self.assertEqual(enrol(path).shape,(10,216))
            path.write_text('word,ab,ba\nyes,a,b\nno,b,c\n')
            with patch('wrapperlab.__main__.load_pair',return_value=trials[0]):
                with self.assertRaisesRegex(ValueError,'Reused'):
                    enrol(path)

    @unittest.skipUnless(shutil.which('ffmpeg'),'FFmpeg required')
    def test_ffv1_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'one.mkv'
            save_video(self.pair[0],p)
            np.testing.assert_array_equal(self.pair[0],decode(p))
            with self.assertRaises(ValueError):
                load_pair(p,p)
