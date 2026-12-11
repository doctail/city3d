import sys, os, math
from multiprocessing import Pool
from PIL import Image
import dio
FPS, DUR = 15, 16
YEARS = [1250, 1700, 1860, 2026]
SEG = DUR / len(YEARS); TR = 0.9
def smooth(t): return t*t*(3-2*t)
def job(i):
    t = i / FPS
    cam = dio.Cam(28 + 30*smooth(t/DUR), 3.0 + 1.1*smooth(t/DUR))
    k = min(int(t // SEG), len(YEARS)-1)
    local = t - k*SEG
    Y = YEARS[k]
    if k+1 < len(YEARS) and local > SEG - TR:
        a = smooth((local-(SEG-TR))/TR)
        A = dio.frame(YEARS[k], cam); B = dio.frame(YEARS[k+1], cam)
        im = Image.blend(A, B, a); Y = round(YEARS[k] + (YEARS[k+1]-YEARS[k])*a)
    else:
        im = dio.frame(Y, cam)
    dio.overlay(im, Y).resize((720, 900), Image.LANCZOS).save(f"{OUT}/f{i:04d}.png")
    return i
OUT = sys.argv[1]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with Pool(max(1, os.cpu_count())) as p:
        for _ in p.imap_unordered(job, range(FPS*DUR)): pass
    print("done")
