"""Persistent daily cache for processed forecast data (no credentials)."""
import json
import hashlib
import os
import tempfile
from pathlib import Path
from datetime import date, datetime


def _encode(value):
    if isinstance(value, datetime):
        return {'__solar_datetime__': value.isoformat()}
    if isinstance(value, date):
        return {'__solar_date__': value.isoformat()}
    raise TypeError(type(value).__name__)


def _decode(value):
    if set(value) == {'__solar_datetime__'}:
        return datetime.strptime(value['__solar_datetime__'], '%Y-%m-%dT%H:%M:%S.%f' if '.' in value['__solar_datetime__'] else '%Y-%m-%dT%H:%M:%S')
    if set(value) == {'__solar_date__'}:
        return datetime.strptime(value['__solar_date__'], '%Y-%m-%d').date()
    return value


def consultar_diario(servicio, clave, fecha, consulta, *, actualizar=False, offline=False, directorio=None):
    """Return (data, source). Never substitute data from another day."""
    root = Path(directorio or os.environ.get('GESTION_SOLAR_CACHE_DIR') or
                Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / 'gestion-solar')
    identidad = json.dumps([1, servicio, clave, fecha.isoformat()], ensure_ascii=False)
    path = root / (hashlib.sha256(identidad.encode()).hexdigest() + '.json')
    guardado = None
    try:
        registro = json.loads(path.read_text(encoding='utf-8'), object_hook=_decode)
        if registro['identidad'] == identidad and isinstance(registro['datos'], list) and registro['datos'] and any(isinstance(x, dict) and x.get('fecha') == fecha for x in registro['datos']):
            guardado = registro['datos']
    except (OSError, ValueError, KeyError, TypeError):
        pass
    if guardado is not None and not actualizar:
        return guardado, 'caché'
    anterior = None
    if servicio.startswith('AEMET') and root.exists():
        for candidate in root.glob('*.json'):
            try:
                rec = json.loads(candidate.read_text(encoding='utf-8'), object_hook=_decode)
                ident = json.loads(rec['identidad'])
                if ident[:3] != [1, servicio, clave] or ident[3] >= fecha.isoformat(): continue
                if not any(isinstance(x,dict) and x.get('fecha') == fecha for x in rec['datos']): continue
                if anterior is None or rec['consultado'] > anterior['consultado']: anterior = rec
            except (OSError, ValueError, KeyError, TypeError): pass
    if offline and anterior is not None:
        return anterior['datos'], 'caché anterior (' + anterior['consultado'] + ')'
    if offline:
        raise RuntimeError(f'No hay caché válida de hoy para {servicio}.')
    import requests
    try:
        datos = consulta()
        if not isinstance(datos, list) or not datos or not any(isinstance(x, dict) and x.get('fecha') == fecha for x in datos):
            raise RuntimeError(f'{servicio}: respuesta sin datos para la fecha solicitada.')
    except (requests.exceptions.RequestException, RuntimeError):
        if guardado is not None:
            return guardado, 'caché (actualización fallida)'
        if anterior is not None:
            return anterior['datos'], 'caché anterior (' + anterior['consultado'] + ')'
        raise
    root.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=root, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump({'identidad': identidad, 'datos': datos, 'consultado': datetime.now().isoformat()}, f, default=_encode, ensure_ascii=False)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return datos, 'red'
