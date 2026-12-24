import cv2,numpy as np
for n in(80,84,88,100,120,135,141,150,165,175,182,230,250,310,325,340,355,375,390,430,500):
    d=cv2.imread(f'f8/{n:04d}.png').astype(int)-cv2.imread(f'fin/{n:04d}.png');print(n,[tuple(d[a:b].reshape(-1,3).mean(0)[::-1].round(1).tolist()) for a,b in((0,240),(240,480),(480,720))])
