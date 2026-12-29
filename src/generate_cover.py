"""Gerador da capa de portfólio 1280x769 — Veritas Gestão & Consultoria."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HERO_IMG = ROOT / "site" / "assets" / "img" / "hero-veritas-b2b.png"
SUMMARY_JSON = ROOT / "outputs" / "veritas_conversao_resumo.json"
OUTPUT_COVER = ROOT / "outputs" / "capa_veritas_b2b_1280x769.png"
DOWNLOADS_COPY = Path.home() / "Downloads" / "capa_veritas_b2b_1280x769.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 769


def _encontrar_chrome() -> str:
    candidatos = (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    )
    for caminho in candidatos:
        if Path(caminho).exists():
            return caminho
    raise FileNotFoundError("Chrome/Edge não encontrado para gerar a capa.")


def _fmt_int(valor: int) -> str:
    return f"{int(valor):,}".replace(",", ".")


def _fmt_pipeline_curto(valor: float) -> str:
    if valor >= 1_000_000:
        return f"R$ {valor / 1_000_000:.2f}M".replace(".", ",")
    return f"R$ {valor / 1_000:.0f} mil"


def _montar_html_capa(hero_uri: str, kpis: dict[str, float | int]) -> str:
    visitas = _fmt_int(int(kpis["visitas"]))
    calculos = _fmt_int(int(kpis["calculos_roi"]))
    leads = _fmt_int(int(kpis["leads_lgpd"]))
    conv = f"{float(kpis['taxa_conversao_pct']):.1f}%".replace(".", ",")
    pipeline = _fmt_pipeline_curto(float(kpis["pipeline_potencial_brl"]))

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>Capa — Veritas Gestão &amp; Consultoria</title>
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      width: 1280px;
      height: 769px;
      overflow: hidden;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: #F4F3F0;
      color: #12151C;
    }}
    .canvas {{
      width: 1280px;
      height: 769px;
      padding: 46px 56px;
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 44px;
      align-items: center;
      background: linear-gradient(135deg, #F8F7F4 0%, #F4F3F0 55%, #E8E4DC 100%);
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 14px;
      border-radius: 999px;
      background: rgba(184, 93, 59, 0.12);
      border: 1px solid rgba(184, 93, 59, 0.36);
      color: #9E4B2D;
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      margin-bottom: 18px;
    }}
    .badge-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #B85D3B;
    }}
    h1 {{
      margin: 0 0 16px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 52px;
      line-height: 1.06;
      letter-spacing: -0.02em;
      color: #1C1F26;
    }}
    h1 span {{
      color: #B85D3B;
    }}
    .subtitle {{
      margin: 0 0 26px;
      font-size: 19px;
      line-height: 1.48;
      color: #4A515E;
      max-width: 520px;
    }}
    .pills {{
      display: flex;
      flex-wrap: nowrap;
      gap: 10px;
      margin-bottom: 30px;
    }}
    .pill {{
      white-space: nowrap;
      padding: 9px 15px;
      border-radius: 999px;
      background: #FFFFFF;
      border: 1px solid #DCD9D2;
      color: #1C1F26;
      font-size: 14px;
      font-weight: 600;
    }}
    .kpi-strip {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      padding: 16px 18px;
      border-radius: 16px;
      background: #FFFFFF;
      border: 1.5px solid #DCD9D2;
      margin-bottom: 24px;
      box-shadow: 0 10px 24px rgba(28, 31, 38, 0.06);
    }}
    .kpi strong {{
      display: block;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 23px;
      color: #1C1F26;
      white-space: nowrap;
    }}
    .kpi-copper strong {{
      color: #B85D3B;
    }}
    .kpi span {{
      display: block;
      font-size: 12px;
      color: #575E6B;
      white-space: nowrap;
    }}
    .signature {{
      font-size: 14px;
      font-weight: 600;
      color: #363C47;
    }}
    .signature span {{
      color: #B85D3B;
    }}
    .browser-mock {{
      width: 100%;
      border-radius: 20px;
      overflow: hidden;
      background: #1C1F26;
      border: 1px solid rgba(28, 31, 38, 0.25);
      box-shadow: 0 28px 64px rgba(28, 31, 38, 0.22);
    }}
    .browser-bar {{
      height: 36px;
      padding: 0 16px;
      background: #12151C;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
    }}
    .dot-r {{ background: #F87171; }}
    .dot-y {{ background: #FBBF24; }}
    .dot-g {{ background: #34D399; }}
    .bar-title {{
      margin-left: 10px;
      font-size: 12px;
      color: #CBD5E1;
    }}
    .hero-photo {{
      width: 100%;
      height: 400px;
      object-fit: cover;
      display: block;
    }}
    .mock-footer {{
      padding: 18px 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: #1C1F26;
      color: #FFFFFF;
    }}
    .mock-footer strong {{
      display: block;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 18px;
      color: #FFFFFF;
    }}
    .mock-footer small {{
      display: block;
      font-size: 13px;
      color: #CBD5E1;
    }}
    .cta-chip {{
      white-space: nowrap;
      padding: 10px 16px;
      border-radius: 999px;
      background: #1F6F54;
      color: #FFFFFF;
      font-size: 13px;
      font-weight: 700;
    }}
  </style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="badge"><span class="badge-dot"></span>Consultoria B2B + ROI + BI</div>
      <h1>Veritas<br><span>Gestão &amp; Consultoria</span></h1>
      <p class="subtitle">
        Landing Page executiva com calculadora de ROI operacional, captação LGPD (SHA-256) e
        painel gerencial de pipeline B2B pronto para Sheets e n8n.
      </p>
      <div class="pills">
        <span class="pill">Landing Page</span>
        <span class="pill">Calc. de ROI</span>
        <span class="pill">UTMs &amp; n8n</span>
        <span class="pill">Pipeline B2B</span>
      </div>
      <div class="kpi-strip">
        <div class="kpi"><strong>{visitas}</strong><span>Visitas (30d)</span></div>
        <div class="kpi"><strong>{calculos}</strong><span>Cálculos ROI</span></div>
        <div class="kpi"><strong>{leads}</strong><span>Leads LGPD</span></div>
        <div class="kpi kpi-copper"><strong>{pipeline}</strong><span>Pipeline</span></div>
      </div>
      <div class="signature">
        Wendell Barbosa Costa <span>·</span> Dados, BI &amp; Automação com IA
      </div>
    </div>

    <div>
      <div class="browser-mock">
        <div class="browser-bar">
          <span class="dot dot-r"></span>
          <span class="dot dot-y"></span>
          <span class="dot dot-g"></span>
          <span class="bar-title">Veritas Gestão &amp; Consultoria · Demo Fictícia</span>
        </div>
        <img class="hero-photo" src="{hero_uri}" alt="Veritas Gestão & Consultoria">
        <div class="mock-footer">
          <div>
            <strong>Diagnóstico · Automação · Margem &amp; BI</strong>
            <small>{conv} conversão · 0 telefones brutos</small>
          </div>
          <span class="cta-chip">ROI 2,0m</span>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def gerar_capa() -> Path:
    """Renderiza a capa PNG RGB exata 1280x769 sincronizada com o JSON e copia para Downloads."""
    chrome = _encontrar_chrome()
    OUTPUT_COVER.parent.mkdir(parents=True, exist_ok=True)
    resumo = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    hero_uri = HERO_IMG.resolve().as_uri()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        html_file = tmp_path / "cover.html"
        raw_png = tmp_path / "raw_cover.png"
        profile_dir = tmp_path / "chrome_profile"
        html_file.write_text(_montar_html_capa(hero_uri, resumo["kpis"]), encoding="utf-8")

        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                f"--user-data-dir={profile_dir}",
                "--hide-scrollbars",
                f"--window-size={COVER_WIDTH},{COVER_HEIGHT}",
                f"--screenshot={raw_png}",
                html_file.as_uri(),
            ],
            check=True,
        )

        with Image.open(raw_png) as img:
            rgb = img.convert("RGB")
            if rgb.size != (COVER_WIDTH, COVER_HEIGHT):
                rgb = rgb.resize((COVER_WIDTH, COVER_HEIGHT), Image.Resampling.LANCZOS)
            rgb.save(OUTPUT_COVER, "PNG", optimize=True)

    if DOWNLOADS_COPY.parent.exists():
        shutil.copy2(OUTPUT_COVER, DOWNLOADS_COPY)

    return OUTPUT_COVER


if __name__ == "__main__":
    destino = gerar_capa()
    with Image.open(destino) as img:
        print(f"COVER={destino} SIZE={img.size} MODE={img.mode} BYTES={destino.stat().st_size}")
