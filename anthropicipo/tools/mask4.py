import mask2 as M; from eng import *; from multiprocessing import get_context
import left
RNG=[(166,174),(191,201),(224,247),(313,320),(394,405),(413,436),(445,461),(480,500),(573,590),(691,705),(845,867)]
def go(n):
    m=np.zeros((1080,1920),np.uint8)
    for t,r in left.W.get(n,[]): m=np.maximum(m,cv2.dilate((mask(t,r['x'],r['y'],r['s'],M.full,wt=max(0,r.get('w',0)))>.12).astype(np.uint8),M.E(25)))
    if n<344 or n>363: cv2.imwrite(f'mask4/{n:04d}.png',m*255)
if __name__=='__main__':
    get_context('fork').Pool(7).map(go,[n for a,b in RNG for n in range(a,b+1)])
    get_context('fork').Pool(7).map(M.go,range(345,364))
    import shutil; [shutil.copy(f'mask2/{n:04d}.png','mask4/') for n in range(345,364)]
