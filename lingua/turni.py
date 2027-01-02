"""Il testimone: una mente sola, studiata a turno dal PC (con la scheda grafica) e dal cloud (sempre acceso, piu' lento).
- PC (variabile REMOTO=copain@indirizzo): all'avvio prende dal cloud il punto se e' piu' avanti del suo; ogni 20 minuti gli manda
  il proprio punto e la versione pubblicata. Finche' arrivano, il cloud non studia: legge soltanto e risponde ai telefoni.
- Cloud (variabile TURNO=cloud): se dal PC non arriva niente da 50 minuti riprende a studiare, partendo dall'ultimo punto del PC
  se e' piu' avanti del suo. Chi e' piu' avanti si riconosce dal numero di passi.
Il trasferimento usa scp con una chiave dedicata (da creare con Giulia): nessuna password nei programmi."""
import os, subprocess, time, shutil, json
import numpy as np

SPEDISCI = 20 * 60; SVEGLIA = 50 * 60

def passi(f):
    try: return int(np.load(f, allow_pickle=False)['t'])
    except Exception: return -1

def _scp(a, b):
    chiave = os.environ.get('CHIAVE'); o = ['scp', '-q', '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=accept-new', '-o', 'ConnectTimeout=20']
    return subprocess.run(o + (['-i', chiave] if chiave else []) + [a, b], timeout=900, capture_output=True).returncode == 0

class PC:
    def __init__(s, casa, log):
        s.casa, s.log, s.remoto = casa, log, os.environ.get('REMOTO'); s.ultimo = 0; s.mandata = 0
    def all_avvio(s, punto):
        if not s.remoto or not os.environ.get('MANDA_PUNTO'): return  # finche' il cloud non studia, il punto del PC e' l'unico
        tmp = os.path.join(s.casa, 'dal_cloud.npz')
        if _scp(f'{s.remoto}:cervello/punto_gpu.npz', tmp):
            a, b = passi(tmp), passi(punto + '.npz')
            if a > b: shutil.copy(punto + '.npz', punto + '_prima_del_cloud.npz') if b >= 0 else None; os.replace(tmp, punto + '.npz'); s.log('preso dal cloud il punto', a, '(il mio era', b, ')')
            else: os.remove(tmp); s.log('il mio punto', b, 'e\' piu\' avanti di quello del cloud', a)
        else: s.log('cloud non raggiungibile: studio da solo')
    def prendi_chiacchierate(s):
        """Ogni 20 minuti: le chiacchierate di oggi e di ieri (solo di chi ha acceso "Impara" nell'app) dal server al PC, per l'insegnante."""
        if not s.remoto or time.time() - getattr(s, 'ultime_chiac', 0) < SPEDISCI: return
        s.ultime_chiac = time.time(); cd = os.path.join(s.casa, 'conversazioni'); os.makedirs(cd, exist_ok=True)
        for g in (time.strftime('%Y-%m-%d'), time.strftime('%Y-%m-%d', time.localtime(time.time() - 86400))):
            _scp(f'{s.remoto}:cervello/conversazioni/{g}.jsonl', os.path.join(cd, g + '.jsonl'))  # se il file non c'e' (nessuna chiacchierata), pazienza
    def dopo_il_punto(s, punto, pub):
        """Ogni 20 minuti, solo se c'e' una versione pubblicata nuova: la manda al cloud (parla.q per primo, parla.json per ultimo:
        il cloud la prende solo quando e' arrivata intera). Il punto di studio (90 MB) solo con MANDA_PUNTO=1, cioe' quando
        anche il cloud studiera' a turno."""
        try: s.prendi_chiacchierate()
        except Exception as e: s.log('chiacchierate non prese:', e)
        if not s.remoto or time.time() - s.ultimo < SPEDISCI: return
        q = os.path.join(pub, 'parla.q'); m = os.path.getmtime(q) if os.path.exists(q) else 0
        manda_punto = bool(os.environ.get('MANDA_PUNTO'))
        if m <= s.mandata and not manda_punto: return
        s.ultimo = time.time(); ok = True
        if manda_punto:
            pr = os.path.join(s.casa, 'prove.json')  # le stesse prove del PC, cosi' i voti del cloud si confrontano con i suoi
            ok = _scp(pr, f'{s.remoto}:cervello/dal_pc/prove.json') if os.path.exists(pr) else True
            ok = ok and _scp(punto + '.npz', f'{s.remoto}:cervello/dal_pc/punto_gpu.npz')
        if m > s.mandata:
            for f in ('parla.q', 'pezzi.json', 'parla.json'):
                if ok and os.path.exists(os.path.join(pub, f)): ok = _scp(os.path.join(pub, f), f'{s.remoto}:cervello/dal_pc/{f}')
            if ok: s.mandata = m
        s.log('mandata al cloud la versione pubblicata' if ok else 'invio al cloud non riuscito')

class Cloud:
    def __init__(s, casa, log):
        s.casa, s.log, s.attivo = casa, log, os.environ.get('TURNO') == 'cloud'; s.dal = os.path.join(casa, 'dal_pc'); os.makedirs(s.dal, exist_ok=True); s.visto = 0
    def pc_acceso(s):
        f = os.path.join(s.dal, 'punto_gpu.npz'); return os.path.exists(f) and time.time() - os.path.getmtime(f) < SVEGLIA
    def all_avvio(s, punto):
        if not s.attivo: return
        f = os.path.join(s.dal, 'punto_gpu.npz')
        if os.path.exists(f) and passi(f) > passi(punto + '.npz'): shutil.copy(f, punto + '.npz'); s.log('riparto dal punto del PC', passi(f))
    def pubblica_dal_pc(s, pub):
        """Se il PC ha pubblicato una versione, il cloud la serve ai telefoni (mente.py la ricarica da sola)."""
        f = os.path.join(s.dal, 'parla.q')
        if os.path.exists(f) and os.path.getmtime(f) > s.visto and os.path.exists(os.path.join(s.dal, 'parla.json')):
            for n in ('pezzi.json', 'parla.json', 'parla.q'):
                if os.path.exists(os.path.join(s.dal, n)): shutil.copy(os.path.join(s.dal, n), os.path.join(pub, n + '.nuovo')); os.replace(os.path.join(pub, n + '.nuovo'), os.path.join(pub, n))
            s.visto = os.path.getmtime(f); s.log('servo la versione pubblicata dal PC')
    def aspetta_il_pc(s, salva, punto, pub):
        """Chiamata a ogni giro: se il PC studia, il cloud si ferma (i lettori continuano). Quando il PC tace, riparte dal suo punto."""
        if not s.attivo or not s.pc_acceso(): return
        salva(); s.log('il PC sta studiando: mi fermo e leggo soltanto')
        while s.pc_acceso(): s.pubblica_dal_pc(pub); time.sleep(60)
        s.pubblica_dal_pc(pub); f = os.path.join(s.dal, 'punto_gpu.npz')
        if passi(f) > passi(punto + '.npz'): shutil.copy(f, punto + '.npz')
        s.log('il PC tace da', SVEGLIA // 60, 'minuti: riparto dal suo punto'); os._exit(3)  # systemd mi riavvia e carico il punto nuovo
