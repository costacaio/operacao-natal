"""Remove as opções de voz da V7, mantendo as gravações existentes."""
from pathlib import Path
import re, json, zipfile, sys
ROOT = Path(__file__).resolve().parent

def patch(html, sw):
    if 'Áudio V7 · Raquel · leitura automática' not in html or 'polo-norte-2026-v7' not in sw:
        raise ValueError('Seleciona a pasta resultado_v7, com index.html e sw.js da V7.')
    def clips_of(s):
        m = re.search(r'const audioClips\s*=\s*', s)
        if not m: raise ValueError('Mapa de audio em falta.')
        return json.JSONDecoder().raw_decode(s[m.end():])[0]
    clips = clips_of(html)
    if len(clips)!=85 or '__chime' not in clips: raise ValueError('Mapa de audio inesperado.')
    def sub(pattern, replacement):
        nonlocal html
        html,n = re.subn(pattern,replacement,html,flags=re.S)
        if n!=1: raise ValueError('Estrutura inesperada: '+pattern[:80])
    sub(r'<details\b[^>]*>\s*<summary[^>]*>⚙️ Opções de voz</summary>.*?</details>', '')
    sub(r"const VOICE_KEY='polo-norte-voice-v6';let prefs=.*?catch\{\}\nfunction saveVoice\(\).*?\n", "const prefs={mode:'recorded',voice:''};\n")
    sub(r'function refreshVoices\(\)\{[^\n]*\}\n','')
    sub(r"\$\('voice-mode'\)\.value=prefs\.mode;.*?(?=\$\('voice'\)\.onclick=)", '')
    html=html.replace('Áudio V7 · Raquel · leitura automática','Áudio V8 · Raquel · leitura automática',1)
    sw=sw.replace('polo-norte-2026-v7','polo-norte-2026-v8')
    if clips_of(html)!=clips: raise ValueError('Os audios foram alterados; operacao cancelada.')
    if any(x in html for x in ['Opções de voz', "$('voice-mode')", "$('voice-choice')", "$('effect-test')", 'refreshVoices()']): raise ValueError('Ainda existem controlos de voz.')
    return html,sw

def main():
    candidates=[Path(sys.argv[1]).expanduser()] if len(sys.argv)>1 else [ROOT/'resultado_v7',ROOT,ROOT.parent/'resultado_v7']
    source=next((p for p in candidates if (p/'index.html').is_file() and (p/'sw.js').is_file()),None)
    if source is None:
        source=Path(input('Caminho da pasta resultado_v7: ').strip().strip('"')).expanduser()
    html,sw=patch((source/'index.html').read_text(encoding='utf-8-sig'),(source/'sw.js').read_text(encoding='utf-8-sig'))
    out=ROOT/'resultado_v8';out.mkdir(exist_ok=True)
    (out/'index.html').write_text(html,encoding='utf-8');(out/'sw.js').write_text(sw,encoding='utf-8')
    with zipfile.ZipFile(out/'Site_Para_Publicar_v8.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in ['index.html','sw.js']:z.write(out/name,name)
    print('V8 criada em:',out)
    print('Os 85 audios foram preservados. Publica index.html e sw.js.')
if __name__=='__main__':
    try:main()
    except Exception as e: print('ERRO:',e);sys.exit(1)
