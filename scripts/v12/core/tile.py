import numpy as np,sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a=np.load('/private/tmp/claude-501/s/964221347074/scratchpad/encl1.npy',mmap_mode='r')
y0,y1,x0,x1,ds,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
Image.fromarray(np.ascontiguousarray(a[y0:y1:ds,x0:x1:ds])).save(out)
