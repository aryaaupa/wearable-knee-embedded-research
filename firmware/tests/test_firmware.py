import ctypes as C
import math
import random
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
lib=C.CDLL(str(ROOT/'build/host/libwearable.so'))
class State(C.Structure):_fields_=[('sum',C.c_int64),('n',C.c_uint32)]
class Config(C.Structure):_fields_=[('mount',C.c_int32),('vnoise',C.c_uint32),('vcal',C.c_uint32),('budget',C.c_uint32)]
class Result(C.Structure):_fields_=[('mean',C.c_int32),('width',C.c_uint32),('n',C.c_uint32),('accepted',C.c_uint32)]
lib.wear_reset.argtypes=[C.POINTER(State)]
lib.wear_push.argtypes=[C.POINTER(State),C.c_int32,C.c_int32]
lib.wear_query.argtypes=[C.POINTER(State),C.POINTER(Config),C.POINTER(Result)]

def oracle_width(noise,cal,n):
    v=(noise+n-1)//n+cal;r=math.isqrt(v);sd=r+(r*r<v)
    return (196*sd+99)//100+2

class FirmwareTests(unittest.TestCase):
 def test_zero_samples_rejected(self):
    s=State();cfg=Config(0,1,1,100);r=Result()
    self.assertEqual(lib.wear_query(C.byref(s),C.byref(cfg),C.byref(r)),-1)
 def test_range_rejection_no_mutation(self):
    s=State();self.assertEqual(lib.wear_push(C.byref(s),180001,0),-1);self.assertEqual(s.n,0)
 def test_overflow_guard(self):
    s=State(0,2**32-1);self.assertEqual(lib.wear_push(C.byref(s),0,0),-2);self.assertEqual(s.n,2**32-1)
 def test_randomized_integer_oracle(self):
    rng=random.Random(20261212)
    for _ in range(200):
      s=State();total=0;n=rng.randint(1,200)
      for _ in range(n):
        t=rng.randint(-180000,180000);h=rng.randint(-180000,180000)
        self.assertEqual(lib.wear_push(C.byref(s),t,h),0);total+=h-t
      cfg=Config(rng.randint(-30000,30000),rng.randrange(2**32),rng.randrange(2**32),5000);r=Result()
      self.assertEqual(lib.wear_query(C.byref(s),C.byref(cfg),C.byref(r)),0)
      trunc=(abs(total)//n)*(1 if total>=0 else -1)
      self.assertEqual(r.mean,trunc-cfg.mount)
      self.assertEqual(r.width,oracle_width(cfg.vnoise,cfg.vcal,n))
      self.assertEqual(r.accepted,r.width<=cfg.budget)
 def test_calibration_floor_prevents_acceptance(self):
    cfg=Config(0,2000000,18000000,5000);r=Result()
    for n in [1,100,1000000,2**32-1]:
      s=State(20000*n,n);self.assertEqual(lib.wear_query(C.byref(s),C.byref(cfg),C.byref(r)),0)
      self.assertFalse(r.accepted);self.assertGreater(r.width,8000)
 def test_more_samples_reduces_conditional_width(self):
    cfg=Config(0,2000000,0,5000);r=Result();widths=[]
    for n in [1,2,5,10,100,1000]:
      s=State(0,n);lib.wear_query(C.byref(s),C.byref(cfg),C.byref(r));widths.append(r.width)
    self.assertEqual(widths,sorted(widths,reverse=True))
 def test_max_variances(self):
    s=State(0,1);cfg=Config(0,2**32-1,2**32-1,2**32-1);r=Result()
    self.assertEqual(lib.wear_query(C.byref(s),C.byref(cfg),C.byref(r)),0)
    self.assertEqual(r.width,oracle_width(cfg.vnoise,cfg.vcal,1))
 def test_reset(self):
    s=State(234,55);lib.wear_reset(C.byref(s));self.assertEqual((s.sum,s.n),(0,0))
if __name__=='__main__':unittest.main()
