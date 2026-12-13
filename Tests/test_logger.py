import unittest
from Tools.logger import *
class Logger(unittest.TestCase):
    def test_fragmentation(self):
        stream=Stream()
        data=b'xR'+packet(0,255,42,120,230)
        self.assertEqual([x for b in data for x in stream.feed(bytes([b]))],[(0,255,42,120,230)])
    def test_crc_and_sync(self):
        stream=Stream()
        a=packet(0,1,0,1,1)
        self.assertEqual(len(list(stream.feed(a[:-1]+bytes([a[-1]^1])+a))),1)
        self.assertEqual(stream.errors,1)
    def test_rollover(self):
        pts=list(measure([(0,255,2**32-6,100,200),(0,0,4,100,200)]))
        self.assertEqual(pts[-1][0],.01)
        self.assertEqual(pts[-1][-1],0)
    def test_integration(self):
        c=fit([0,0,0,0],[10000,1000,10000,5000])
        r=list(measure(((0,i%256,i*10,10000,10000) for i in range(361)),c))
        self.assertAlmostEqual(r[-1][7],5)
    def test_gap_and_clip(self):
        pts=list(measure([(0,1,10,1,1),(0,3,30,1,1),(4,4,40,1,1),(0,5,50,1,1)]))
        self.assertEqual(pts[-1][7],0)
        self.assertEqual(pts[1][-1],1)
    def test_bad_fit(self):
        with self.assertRaises(ValueError):fit([1]*4,[2]*4)
    def test_corrupt_calibration(self):
        for row in ([0,1], [0,math.nan,0,1], [0,0,0,-2], [True,0,1,0],
                    [0,math.inf,0,1], [40951,0,0,1]):
            with self.assertRaises(ValueError):fit(row,[20000,900,30000,4500])
    def test_reset(self):
        with self.assertRaises(ValueError):
            list(measure([(0,9,110,50,60),(0,0,10,40,30)]))
    def test_offset(self):
        c=fit([100,0,1000,100],[10100,500,21000,4100])
        self.assertEqual(next(measure([(0,0,0,5100,11000)],c))[4:6],(250,2100))
if __name__=='__main__':unittest.main()
