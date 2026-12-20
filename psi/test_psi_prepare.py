import struct,unittest
import numpy as np
from psi_prepare import read_b16,preprocess

class TestPSI(unittest.TestCase):
    def test_signed_reader(self):
        expected=np.array([[-3,0],[4,2048]],dtype='<i2'); off=1024
        blob=b'PCO-'+struct.pack('<4I',off+8,off,2,2)+bytes(off-20)+expected.tobytes()
        np.testing.assert_array_equal(read_b16(blob,2,2),expected)
        with self.assertRaises(ValueError): read_b16(blob[:-2],2,2)
    def test_calibrated_affine_scene(self):
        h,w=12,14
        signal=np.tile(np.arange(w,dtype=np.float32),(h,1))
        profile=np.arange(1,h+1,dtype=np.float32)
        bkg=np.full((h,w),20,dtype=np.float32)
        out,lo,hi=preprocess(bkg+signal*profile[:,None],bkg,profile,[1,1,13,11])
        self.assertEqual(out.shape,(256,512)); self.assertEqual(out.dtype,np.uint8)
        self.assertEqual((out.min(),out.max()),(0,255))
        np.testing.assert_array_equal(out[0],out[-1])
        self.assertGreater(hi,lo)
        with self.assertRaises(ValueError):preprocess(bkg,bkg,np.zeros(h),[0,0,w,h])
if __name__=='__main__': unittest.main()
