import subprocess as s,re,time,base64,sys
P='com.edoardonegri.readY'
def adb(*a,t=90):
    try: return s.run(['adb',*a],capture_output=True,timeout=t).stdout
    except s.TimeoutExpired: return b''
def sh(c,t=90): return adb('shell',c,t=t).decode(errors='ignore').strip()
def shot(n):
    open('s.png','wb').write(adb('exec-out','screencap','-p')); s.run('convert s.png -resize 300x -quality 60 s.jpg',shell=True)
    b=base64.b64encode(open('s.jpg','rb').read()).decode()
    for i in range(0,len(b),800): print('IMG',n,i//800,b[i:i+800])
def nodes():
    for _ in range(4):
        sh('uiautomator dump /sdcard/u.xml'); x=sh('cat /sdcard/u.xml')
        if '<node' in x: return x
        time.sleep(3)
    return ''
def tap(*words):
    x=nodes()
    for w in words:
        for m in re.finditer(r'<node [^>]*>',x):
            n=m[0]
            if re.search(r'(text|content-desc)="[^"]*'+w+'[^"]*"',n,re.I):
                a=list(map(int,re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',n).groups()))
                sh(f'input tap {(a[0]+a[2])//2} {(a[1]+a[3])//2}'); print('CHECK tapped',w); time.sleep(5); return True
    print('CHECK no',words,re.findall(r'text="([^"]+)"',x)[:20]); return False
def tapx(*w):
    x=nodes()
    for m in re.finditer(r'<node [^>]*>',x):
        t=re.search(r' text="([^"]*)"',m[0])
        if t and t[1].lower() in w:
            a=list(map(int,re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',m[0]).groups()))
            sh(f'input tap {(a[0]+a[2])//2} {(a[1]+a[3])//2}'); print('CHECK tapped',t[1]); time.sleep(5); return True
    print('CHECK no',w,re.findall(r' text="([^"]+)"',x)[:20]); return False
def start():
    print('CHECK',sh(f'am start -W -n {P}/io.github.edoardonegri.ready.MainActivity').replace('\n',' | ')); time.sleep(12)
def grant():
    tap('Choose the Read_y'); tap('use this folder'); tapx('allow','allow access'); time.sleep(6)
def backup(): return sh('cat /sdcard/Documents/Read_y/.backup.json')
open('b.txt','w').write('\n\n'.join(f'Paragraph {i}. '+'The quick brown fox jumps over the lazy dog. '*12 for i in range(400)))
adb('root'); time.sleep(4); adb('wait-for-device'); sh('settings put global hide_error_dialogs 1'); time.sleep(50)
sh('mkdir -p /sdcard/Documents/Read_y'); adb('push','b.txt','/sdcard/Documents/Read_y/Foxes.txt')
print('CHECK install old',adb('install','old.apk')); sh('logcat -b crash -c')
start(); shot('a1'); grant(); shot('a2')
for _ in range(3): tapx('skip','got it','not now','close','done','skip the tour','no thanks')
if not tap('Foxes'): sh('input tap 200 700'); time.sleep(5)
time.sleep(5); shot('a3')
for _ in range(25): sh('input swipe 950 1200 150 1200 120'); time.sleep(.7)
time.sleep(2); shot('a4'); sh('input keyevent KEYCODE_HOME'); time.sleep(6)
b=backup(); print('CHECK before',re.sub(r'\s+',' ',b)[:900])
print('CHECK other key over it',s.run('adb install -r new.apk',shell=True,capture_output=True,text=True).stderr[-160:].replace('\n',' '))
print('CHECK uninstall',adb('uninstall',P)); print('CHECK files',sh('ls -la /sdcard/Documents/Read_y').replace('\n',' | '))
print('CHECK install new',adb('install','new.apk')); start(); grant(); shot('b1'); sh('input keyevent KEYCODE_HOME'); time.sleep(6)
c=backup(); print('CHECK after',re.sub(r'\s+',' ',c)[:900]); print('CHECK prefs',re.sub(r'\s+',' ',sh(f'cat /data/data/{P}/shared_prefs/state.xml'))[:600])
start(); 
if not tap('Foxes'): sh('input tap 200 700')
time.sleep(6); shot('b2'); print('CHECK pid',sh(f'pidof {P}')); print('CHECK crash',sh('logcat -d -b crash | head -20'))
