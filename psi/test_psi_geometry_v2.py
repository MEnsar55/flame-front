"""Tests for the PSI geometry revision; synthetic tests do not imply raw-data QC."""
import argparse
import csv
import json
import pathlib
import struct
import tempfile
import unittest
import zipfile
from unittest.mock import patch

import numpy as np
from psi_prepare import preprocess
from psi_empirical import row_profile, read_conditions
from psi_geometry_v2 import (
    square_geometry, crop_roi, crop_boundary_qc, corrected_frame, process, validate,
    PRIMARY, CONTROL, GEOMETRY_VERSION,
)
import psi_geometry_v2 as v2

HERE=pathlib.Path(__file__).resolve().parent
CONDITIONS = pathlib.Path(__import__('os').environ.get('PSI_CONDITIONS', HERE/'Exp_conditions_database.csv'))


class GeometryTests(unittest.TestCase):
    def test_three_real_camera_shapes(self):
        expected = [
            (592,272,.2424,[24,0,568,272],.25755,1.088235294117647),
            (592,256,.2516,[40,0,552,256],.2516,1.15625),
            (576,272,.25,[16,0,560,272],.265625,1.0588235294117647),
        ]
        for w,h,p,roi,pitch,legacy_ratio in expected:
            g = square_geometry(w,h,p)
            self.assertEqual(crop_roi(g),roi)
            self.assertEqual(g['crop_width'],2*g['crop_height'])
            self.assertAlmostEqual(g['output_nominal_mm_per_pixel_x'],pitch)
            self.assertEqual(g['output_nominal_mm_per_pixel_x'],g['output_nominal_mm_per_pixel_y'])
            self.assertAlmostEqual(g['legacy_pitch_x_over_y'],legacy_ratio)
            self.assertEqual(g['corrected_pitch_x_over_y'],1)
        with self.assertRaises(ValueError):
            square_geometry(592,272,float('nan'))

    def test_all_eligible_conditions(self):
        cases=read_conditions(CONDITIONS)
        self.assertEqual(len(cases),34)
        self.assertNotIn(17,cases)
        for k,c in cases.items():
            h,w=c['raw_shape_hw']
            geometry=square_geometry(w,h,c['nominal_raw_mm_per_pixel'])
            self.assertEqual(geometry['source_pixels_per_output_x'],geometry['source_pixels_per_output_y'])

    def test_synthetic_circular_edge_keeps_aspect(self):
        h,w=256,592
        yy,xx=np.ogrid[:h,:w]
        disk=((xx-(w-1)/2)**2+(yy-(h-1)/2)**2<=64**2).astype(np.float32)*1000
        g=square_geometry(w,h,.2516)
        gain=np.linspace(.7,1.3,h)
        bg=np.full((h,w),20)
        raw=np.rint(disk*gain[:,None]+bg).astype(np.int16)
        corrected,_,_=corrected_frame(raw,bg,gain,g)
        legacy,_,_=preprocess(raw,bg,gain,[0,0,w,h])
        def bbox_ratio(image):
            y,x=np.nonzero(image>=128)
            return (np.ptp(x)+1)/(np.ptp(y)+1)
        self.assertAlmostEqual(bbox_ratio(corrected),1.0,delta=.015)
        self.assertLess(bbox_ratio(legacy),.89)
        self.assertGreater(bbox_ratio(legacy),.84)

    def test_empirical_profile_recovery_and_blank_rejection(self):
        h,w=272,592
        gain=np.linspace(.65,1.35,h)
        x_pattern=np.linspace(700,900,w)
        samples=[gain[:,None]*x_pattern[None,:]*(1+.01*j) for j in range(32)]
        estimate,low=row_profile(samples)
        self.assertFalse(low.any())
        self.assertLess(np.max(np.abs(estimate[8:-8]-gain[8:-8])),.02)
        with self.assertRaises(ValueError):
            row_profile([np.zeros((h,w)) for _ in range(8)])

    def test_boundary_qc_descriptive_fraction(self):
        g=square_geometry(592,272,.2424)
        x=np.ones((272,592))
        q=crop_boundary_qc([x],g)
        self.assertAlmostEqual(q['omitted_positive_signal_fraction_median'],48/592)
        x[:,:24]=0;x[:,-24:]=0
        q=crop_boundary_qc([x],g)
        self.assertEqual(q['omitted_positive_signal_fraction_median'],0)

    def test_end_to_end_synthetic_b16_zip(self):
        h,w=272,592
        with tempfile.TemporaryDirectory(dir=HERE) as directory:
            root=pathlib.Path(directory)
            source=root/'sample.zip'
            background=root/'means.npz'
            out=root/'out'
            rng=np.random.default_rng(14)
            bg=np.full((h,w),30,dtype=np.float32)
            np.savez(background, EXP_01=bg)
            gain=np.linspace(.7,1.3,h,dtype=np.float32)
            x=np.linspace(500,1100,w,dtype=np.float32)
            with zipfile.ZipFile(source,'w') as z:
                for i in range(1,9):
                    arr=np.rint((gain[:,None]*x[None,:])+bg+rng.normal(0,2,(h,w))).astype('<i2')
                    offset=1024
                    size=offset+arr.nbytes
                    header=b'PCO-'+struct.pack('<4I',size,offset,w,h)+bytes(offset-20)
                    z.writestr(f'EXP_1_Plif/Plif_{i:04d}.b16',header+arr.tobytes())
            args=argparse.Namespace(raw=source,means=background,conditions=CONDITIONS,out=out,run=[1],frames_per_run=0,jobs=2)
            original_md5=v2.file_md5(source)
            # Synthetic fixture is deliberately not the real Zenodo archive.
            with patch.object(v2,'SOURCE_MD5',original_md5),patch.object(v2,'expected_count',lambda _:8):
                process(args)
                q=validate(out,require_complete=False)
            self.assertEqual(q['raw_frame_count'],8)
            self.assertEqual(q['png_count'],16)
            self.assertTrue(q['all_output_nominal_square_pixels'])
            self.assertEqual(q['geometry_version'],GEOMETRY_VERSION)
            self.assertEqual(q['primary_variant'],PRIMARY)
            with (out/'file_inventory.csv').open() as f:
                row=next(csv.DictReader(f))
            self.assertEqual(int(row['bytes']),(out/'EXP_01.zip').stat().st_size)
            with zipfile.ZipFile(out/'EXP_01.zip') as z:
                self.assertIn(f'{PRIMARY}/0001.png',z.namelist())
                self.assertIn(f'{CONTROL}/0001.png',z.namelist())
                g=json.loads(z.read('profile.json'))['geometry']
                self.assertEqual(g['source_pixels_per_output_x'],g['source_pixels_per_output_y'])

if __name__=='__main__':
    unittest.main(verbosity=2)
