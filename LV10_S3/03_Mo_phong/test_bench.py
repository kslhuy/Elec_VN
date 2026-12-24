"""Synthetic checks, never written to the operator worksheet."""
import unittest
import bench

class Checks(unittest.TestCase):
    def dataset(self):
        rows=bench.template()
        for row in rows:
            if row['Stage']!='CAL':continue
            hz=row['Hz']
            v=float(row['Set_V'])
            delta=.00001
            dmm=1.002*v+(0 if hz else delta)
            row.update(DMM_V=dmm,DC_bias_V=delta,Load_ohm=1e6,MON_RAW_V=.999*dmm+.012)
        return rows

    def test_nominal(self):
        rows=self.dataset()
        result,fits=bench.reduce(rows)
        self.assertEqual(len(result),293)
        self.assertEqual(len(fits),37)
        for r,hz,gain,off,cmd in fits:
            if r=='MON':
                self.assertAlmostEqual(gain,.999)
                self.assertAlmostEqual(off,12.)
                self.assertTrue(cmd.startswith('CAL MON '))
            else:
                self.assertAlmostEqual(gain,1.002)
                self.assertAlmostEqual(off,.01)
                self.assertTrue(cmd.startswith(f'CAL SET {r} {bench.anchors().index(hz)} '))
    def test_no_fabricated_results(self):
        rows=bench.template()
        report,fits=bench.reduce(rows)
        self.assertEqual(len(fits),36)
        self.assertFalse(any(f[-1].startswith('CAL ') for f in fits))
        self.assertTrue(all(x['Guard_0p5pct']=='Missing DMM'for x in report))
    def test_bad_data(self):
        for change in [dict(DMM_V='nan'),dict(DMM_V='1e309'),dict(Hz=10),dict(Range=2),dict(U95_V=-.01)]:
            rows=self.dataset()
            rows[0].update(change)
            with self.assertRaises(ValueError):bench.reduce(rows)
        rows=self.dataset()
        with self.assertRaises(ValueError):bench.reduce(rows+[rows[0]])
    def test_screen(self):
        row=dict(bench.template()[0],Stage='TEST',Set_V='-0,1',DMM_V='-0,1001',DUT_V='-0.101',U95_V=.0001)
        report,_=bench.reduce([row,dict(row,DMM_V='-0.1005'),dict(row,DMM_V='-0.101')])
        self.assertEqual([r['Guard_0p5pct'] for r in report],['Inside','Overlap','Outside'])
        self.assertAlmostEqual(report[0]['Source_pct'],.1)
        self.assertAlmostEqual(report[0]['DUT_pct'],100*.0009/.1001)
    def test_refuse_bad_trim(self):
        self.assertFalse(bench.recommendation(0,45,.95,0).startswith('CAL '))
        self.assertFalse(bench.recommendation(0,0,1,.00051).startswith('CAL '))
        rows=self.dataset()
        rows[0]['Load_ohm']=1e5
        rows[6]['DC_bias_V']=''
        _,fits=bench.reduce(rows)
        self.assertEqual(fits[0][-1],'Check equal load')
        self.assertEqual(fits[4][-1],'Need both DC bias values')

if __name__=='__main__':unittest.main()
