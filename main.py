import re,os
i=os.environ.get('MAKEFUN_INPUT_DIR','/input');o=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
f=os.listdir(i)[0]
open(o+'/'+f[:-3]+'.out','w').write(str(sum(map(int,re.findall(rb'took=(\d+)ms',open(i+'/'+f,'rb').read())))))
