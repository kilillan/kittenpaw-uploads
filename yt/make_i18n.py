"""Build yt/localize.json: translated titles + short translated descriptions (keeping the Amazon links)."""
import json, re
from titles_i18n import T
LANGS = ["ja", "es", "pt"]
L = {  # English product label -> (ja, es, pt)
"NVMe SSD 1TB (faster loading, fewer stutters)": ("NVMe SSD 1TB（読み込みが速く、カクつきにくい）", "SSD NVMe de 1 TB (cargas más rápidas, menos tirones)", "SSD NVMe de 1 TB (carregamento mais rápido, menos travamentos)"),
"32GB RAM kit (check DDR4 or DDR5 for your PC)": ("メモリ32GBキット（DDR4かDDR5か確認）", "Kit de RAM de 32 GB (comprueba si tu PC usa DDR4 o DDR5)", "Kit de RAM de 32 GB (verifique se seu PC usa DDR4 ou DDR5)"),
"Thermal paste (helps with overheating crashes)": ("サーマルペースト（熱によるクラッシュ対策）", "Pasta térmica (ayuda con crashes por sobrecalentamiento)", "Pasta térmica (ajuda com crashes por superaquecimento)"),
"Graphics card with full DirectX 12 support": ("DirectX 12に完全対応したグラフィックボード", "Tarjeta gráfica con soporte completo de DirectX 12", "Placa de vídeo com suporte completo a DirectX 12"),
"16GB graphics card (for running local AI models)": ("16GBグラフィックボード（ローカルAI用）", "Tarjeta gráfica de 16 GB (para IA local)", "Placa de vídeo de 16 GB (para IA local)"),
"USB microphone for PC": ("PC用USBマイク", "Micrófono USB para PC", "Microfone USB para PC"),
"Gaming headset with mic": ("マイク付きゲーミングヘッドセット", "Auriculares gaming con micrófono", "Headset gamer com microfone"),
"Quest Link cable (USB-C, 16 ft)": ("Quest Linkケーブル（USB-C、5m）", "Cable Quest Link (USB-C, 5 m)", "Cabo Quest Link (USB-C, 5 m)"),
"USB 3.0 PCIe card (more stable VR connection)": ("USB 3.0 PCIeカード（VR接続を安定させる）", "Tarjeta PCIe USB 3.0 (conexión VR más estable)", "Placa PCIe USB 3.0 (conexão VR mais estável)"),
"Cat 8 Ethernet cable (more stable than Wi-Fi)": ("Cat 8 LANケーブル（Wi-Fiより安定）", "Cable Ethernet Cat 8 (más estable que el Wi-Fi)", "Cabo de rede Cat 8 (mais estável que o Wi-Fi)"),
"Wi-Fi 6E PCIe adapter": ("Wi-Fi 6E PCIeアダプター", "Adaptador PCIe Wi-Fi 6E", "Adaptador PCIe Wi-Fi 6E"),
"Xbox Wireless Controller": ("Xbox ワイヤレス コントローラー", "Mando inalámbrico Xbox", "Controle sem fio Xbox"),
"Xbox Wireless Adapter for Windows": ("Windows用Xboxワイヤレスアダプター", "Adaptador inalámbrico Xbox para Windows", "Adaptador sem fio Xbox para Windows"),
"Racing wheel and pedals": ("ハンドルコントローラー＋ペダル", "Volante y pedales", "Volante e pedais"),
"Flight stick (HOTAS)": ("フライトスティック（HOTAS）", "Joystick de vuelo (HOTAS)", "Joystick de voo (HOTAS)"),
"Windows 11 Pro (genuine license)": ("Windows 11 Pro（正規ライセンス）", "Windows 11 Pro (licencia original)", "Windows 11 Pro (licença original)"),
"USB flash drive 64GB (for Windows install media)": ("USBメモリ64GB（Windowsインストールメディア用）", "Memoria USB de 64 GB (para instalar Windows)", "Pendrive de 64 GB (para instalar o Windows)"),
"Gaming mouse": ("ゲーミングマウス", "Ratón gaming", "Mouse gamer"),
"Large mouse pad": ("大きめのマウスパッド", "Alfombrilla de ratón grande", "Mousepad grande"),
"1080p webcam": ("1080pウェブカメラ", "Webcam 1080p", "Webcam 1080p"),
}
DISC = ("※この概要欄にはアフィリエイトリンクが含まれます（Amazonアソシエイトとして適格販売により収入を得ています）",
        "Esta descripción contiene enlaces de afiliado. Como Asociado de Amazon, gano con las compras que cumplen los requisitos.",
        "Esta descrição contém links de afiliado. Como Associado da Amazon, ganho com compras qualificadas.")
BODY = ("この動画では、{t}を手順つきで解説しています（音声は英語です。字幕もご利用ください）。",
        "En este video te explico paso a paso: {t}. (El audio está en inglés; puedes activar los subtítulos.)",
        "Neste vídeo eu mostro passo a passo: {t}. (O áudio está em inglês; você pode ativar as legendas.)")
plan = {p["id"]: p["description"] for p in json.load(open("yt/plan.json"))}
out = []
for vid, titles in T.items():
    links = re.findall(r"▼(.+)\n(https://\S+)", plan.get(vid, ""))
    loc = {}
    for i, lang in enumerate(LANGS):
        title = titles[i][:100]
        parts = []
        if links:
            parts.append(DISC[i])
            parts += [f"▼{L[lab][i]}\n{url}" for lab, url in links]
            parts.append("")
        parts.append(BODY[i].format(t=title))
        desc = "\n".join(parts)
        assert "<" not in desc and ">" not in desc and "<" not in title
        loc[lang] = {"title": title, "description": desc}
    out.append({"id": vid, "localizations": loc})
json.dump(out, open("yt/localize.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "videos")
print(out[0]["localizations"]["ja"]["description"])
