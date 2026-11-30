"""Textos para publicar en Instagram, TikTok y Facebook."""
from __future__ import annotations


def _hashtags(lista: list[str]) -> list[str]:
    salida = []
    for h in lista:
        h = "#" + h.strip().lstrip("#").replace(" ", "")
        if len(h) > 1 and h.lower() not in (x.lower() for x in salida):
            salida.append(h)
    return salida


def armar_descripcion(guion: dict, registro: dict, cfg: dict) -> tuple[str, dict]:
    pub = guion["publicacion"]
    tags = _hashtags(pub["hashtags"])
    m = cfg["marca"]
    contacto = " · ".join(x for x in (m.get("whatsapp") and f"WhatsApp {m['whatsapp']}",
                                      m.get("sitio_web"), m.get("usuario_redes")) if x)
    textos = {
        "instagram": f"{pub['instagram'].strip()}\n\n{pub['pregunta_para_comentarios']}"
                     + (f"\n\n{contacto}" if contacto else "") + "\n\n" + " ".join(tags),
        "tiktok": f"{pub['tiktok'].strip()} " + " ".join(tags[:6]),
        "facebook": f"{pub['facebook'].strip()}\n\n{pub['pregunta_para_comentarios']}"
                    + (f"\n{contacto}" if contacto else "") + "\n\n" + " ".join(tags[:8]),
        "hashtags": tags,
    }
    guion_txt = "\n".join(
        f"**Escena {e['numero']} · {e['proposito']}**\n" +
        "\n".join(f"- *{l['hablante']}*: {l['texto']}" for l in e["lineas"])
        for e in guion["escenas"])
    md = f"""# {guion['titulo']}

- **Fecha:** {registro['fecha']} · publicar a las **{registro['hora_publicacion']}** (hora Colombia)
- **Estado:** {registro['estado']}
- **Duración:** {registro.get('duracion', '?')} s
- **Video:** {registro.get('video_url') or '(se adjunta en la publicación del día)'}

## Instagram (Reels)
```
{textos['instagram']}
```

## TikTok
```
{textos['tiktok']}
```

## Facebook
```
{textos['facebook']}
```

## Hashtags
{' '.join(tags)}

## Guion
{guion_txt}
"""
    return md, textos
