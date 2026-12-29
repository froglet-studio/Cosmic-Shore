# Saves the shared PlayerPrefs / EditorPrefs this shoot could touch; "restore" puts back any that differ.
import winreg,json,sys,re
P=r'Software\Unity\UnityEditor\Froglet Games\Cosmic Shore'; E=r'Software\Unity Technologies\Unity Editor 5.x'; S=r'C:\Claude\footage-loop\prefs\snapshot-latest.json'
def read(path,rx):
    out={}
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,path) as k:
        i=0
        while True:
            try:n,v,t=winreg.EnumValue(k,i)
            except OSError:break
            i+=1
            if re.match(rx,n) and t==winreg.REG_DWORD: out[n]=v
    return out
cur={'p':read(P,r'gfx\.|CosmicShore\.OfflinePreferred'),'e':read(E,r'Load Main_Menu')}
if len(sys.argv)<2:
    json.dump(cur,open(S,'w'),indent=1); print(cur)
else:
    old=json.load(open(S))
    for sec,path in (('p',P),('e',E)):
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,path,0,winreg.KEY_SET_VALUE) as k:
            for n,v in old[sec].items():
                if cur[sec].get(n)!=v: print('restore',n,cur[sec].get(n),'->',v); winreg.SetValueEx(k,n,0,winreg.REG_DWORD,v)
    print('prefs checked')
