/* Calculadora determinística de ROI Operacional (F3) — paridade exata com src/roi_engine.py */
(function () {
  "use strict";

  const SEMANAS_POR_MES = 4.33;

  const TRILHAS_CONSULTORIA = {
    "Diagnóstico & Governança Comercial": {
      ticket_referencia_brl: 12000,
      eficiencia_padrao_pct: 30
    },
    "Automação de Processos & CRM (n8n/IA)": {
      ticket_referencia_brl: 24000,
      eficiencia_padrao_pct: 45
    },
    "Reestruturação de Margem & BI Executivo": {
      ticket_referencia_brl: 42000,
      eficiencia_padrao_pct: 55
    }
  };

  function roundHalfToEven(n, casas) {
    const fator = Math.pow(10, casas);
    const scaled = n * fator;
    const floor = Math.floor(scaled);
    const diff = scaled - floor;
    if (Math.abs(diff - 0.5) < 1e-12) {
      return (floor % 2 === 0 ? floor : floor + 1) / fator;
    }
    return Math.round(scaled) / fator;
  }

  function arredondar1(n) {
    return roundHalfToEven(n, 1);
  }

  function arredondar2(n) {
    return roundHalfToEven(n, 2);
  }

  function formatarBrl(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
      style: "currency",
      currency: "BRL",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  function formatarDecimal(valor) {
    return Number(valor || 0).toFixed(1).replace(".", ",");
  }

  function validarNumero(valor, nome, minimo, maximo, inteiro) {
    if (typeof valor === "boolean" || typeof valor !== "number" || !Number.isFinite(valor)) {
      throw new Error(nome + " deve ser numérico.");
    }
    if (inteiro && !Number.isInteger(valor)) {
      throw new Error(nome + " deve ser um número inteiro.");
    }
    if (valor < minimo || valor > maximo) {
      throw new Error(nome + " deve estar entre " + minimo + " e " + maximo + ".");
    }
    return valor;
  }

  function classificarPrioridade(paybackMeses) {
    if (typeof paybackMeses === "boolean" || typeof paybackMeses !== "number" || paybackMeses <= 0) {
      throw new Error("payback_meses deve ser maior que zero.");
    }
    if (paybackMeses <= 4.0) {
      return "Alta Prioridade";
    }
    if (paybackMeses <= 8.0) {
      return "Prioridade Média";
    }
    return "Avaliação Estratégica";
  }

  function simularRoiOperacional(
    colaboradores,
    horasManuaisSemana,
    custoHoraBrl,
    ganhoEficienciaPct,
    investimentoProjetoBrl
  ) {
    const colab = validarNumero(colaboradores, "colaboradores", 2, 200, true);
    const horasSem = validarNumero(horasManuaisSemana, "horas_manuais_semana", 1.0, 40.0, false);
    const custoHora = validarNumero(custoHoraBrl, "custo_hora_brl", 25.0, 500.0, false);
    const eficiencia = validarNumero(ganhoEficienciaPct, "ganho_eficiencia_pct", 10.0, 80.0, false);
    const investimento = validarNumero(
      investimentoProjetoBrl,
      "investimento_projeto_brl",
      5000.0,
      500000.0,
      false
    );

    const horasManuaisMes = colab * horasSem * SEMANAS_POR_MES;
    const horasRecuperadasMes = horasManuaisMes * (eficiencia / 100.0);
    const economiaMensalBrl = horasRecuperadasMes * custoHora;
    const economiaAnualBrl = economiaMensalBrl * 12.0;
    const ganhoLiquido12mBrl = economiaAnualBrl - investimento;
    const roi12mPct = (ganhoLiquido12mBrl / investimento) * 100.0;
    const paybackMeses = investimento / economiaMensalBrl;

    return {
      colaboradores: colab,
      horas_manuais_semana: arredondar1(horasSem),
      custo_hora_brl: arredondar2(custoHora),
      ganho_eficiencia_pct: arredondar1(eficiencia),
      investimento_projeto_brl: arredondar2(investimento),
      horas_manuais_mes: arredondar1(horasManuaisMes),
      horas_recuperadas_mes: arredondar1(horasRecuperadasMes),
      economia_mensal_brl: arredondar2(economiaMensalBrl),
      economia_anual_brl: arredondar2(economiaAnualBrl),
      ganho_liquido_12m_brl: arredondar2(ganhoLiquido12mBrl),
      roi_12m_pct: arredondar1(roi12mPct),
      payback_meses: arredondar1(paybackMeses),
      classificacao_prioridade: classificarPrioridade(paybackMeses)
    };
  }

  let ultimaSimulacao = null;

  function showFeedback(el, texto, isError) {
    if (!el) {
      return;
    }
    if (!texto) {
      el.textContent = "";
      el.className = "form-feedback";
      return;
    }
    el.textContent = texto;
    el.className = "form-feedback is-visible " + (isError ? "is-error" : "is-success");
  }

  function recalcular(emitirEvento) {
    const inpColab = document.getElementById("roi-colaboradores");
    const inpHoras = document.getElementById("roi-horas");
    const inpCusto = document.getElementById("roi-custo-hora");
    const inpEfic = document.getElementById("roi-eficiencia");
    const inpInv = document.getElementById("roi-investimento");
    const feedback = document.getElementById("roi-feedback");

    if (!inpColab || !inpHoras || !inpCusto || !inpEfic || !inpInv) {
      return null;
    }

    try {
      const res = simularRoiOperacional(
        parseInt(inpColab.value, 10),
        parseFloat(inpHoras.value),
        parseFloat(inpCusto.value),
        parseFloat(inpEfic.value),
        parseFloat(inpInv.value)
      );
      ultimaSimulacao = res;

      const elAnual = document.getElementById("res-economia-anual");
      const elPrioridade = document.getElementById("res-prioridade-label");
      const elMensal = document.getElementById("res-economia-mensal");
      const elHoras = document.getElementById("res-horas-mes");
      const elLiquido = document.getElementById("res-ganho-liquido");
      const elRoiPct = document.getElementById("res-roi-pct");
      const elPayback = document.getElementById("res-payback");

      if (elAnual) elAnual.textContent = formatarBrl(res.economia_anual_brl);
      if (elPrioridade) {
        elPrioridade.textContent =
          res.classificacao_prioridade +
          " · Payback estimado em " +
          formatarDecimal(res.payback_meses) +
          " meses";
      }
      if (elMensal) elMensal.textContent = formatarBrl(res.economia_mensal_brl);
      if (elHoras) elHoras.textContent = formatarDecimal(res.horas_recuperadas_mes) + " h/mês";
      if (elLiquido) elLiquido.textContent = formatarBrl(res.ganho_liquido_12m_brl);
      if (elRoiPct) elRoiPct.textContent = formatarDecimal(res.roi_12m_pct) + "%";
      if (elPayback) elPayback.textContent = formatarDecimal(res.payback_meses) + " meses";

      showFeedback(feedback, "", false);

      if (emitirEvento && window.VeritasTracker) {
        window.VeritasTracker.track("roi_calculation_run", {
          section: "calculadora-roi",
          metadata: {
            prioridade: res.classificacao_prioridade,
            payback_meses: String(res.payback_meses),
            roi_12m_pct: String(res.roi_12m_pct)
          }
        });
      }
      return res;
    } catch (err) {
      showFeedback(feedback, err.message || "Verifique os valores informados.", true);
      return null;
    }
  }

  function montarResumoTexto(trilha, res) {
    return (
      "ROI estimado — " +
      trilha +
      ": " +
      res.colaboradores +
      " colaboradores, economia de " +
      formatarBrl(res.economia_mensal_brl) +
      "/mês (" +
      formatarDecimal(res.horas_recuperadas_mes) +
      " h/mês), ROI 12m de " +
      formatarDecimal(res.roi_12m_pct) +
      "% e payback de " +
      formatarDecimal(res.payback_meses) +
      " meses (" +
      res.classificacao_prioridade +
      ")."
    );
  }

  window.VeritasRoiCalculator = Object.freeze({
    SEMANAS_POR_MES: SEMANAS_POR_MES,
    TRILHAS_CONSULTORIA: TRILHAS_CONSULTORIA,
    classificarPrioridade: classificarPrioridade,
    simularRoiOperacional: simularRoiOperacional,
    recalcular: recalcular,
    getUltimaSimulacao: function () {
      return ultimaSimulacao;
    }
  });

  document.addEventListener("DOMContentLoaded", function () {
    const selTrilha = document.getElementById("roi-trilha");
    const inpInv = document.getElementById("roi-investimento");
    const inpEfic = document.getElementById("roi-eficiencia");
    const btnCalcular = document.getElementById("btn-calcular-roi");
    const btnLevar = document.getElementById("btn-levar-roi");

    if (selTrilha) {
      selTrilha.addEventListener("change", function () {
        const cfg = TRILHAS_CONSULTORIA[selTrilha.value];
        if (cfg && inpInv && inpEfic) {
          inpInv.value = String(cfg.ticket_referencia_brl);
          inpEfic.value = String(cfg.eficiencia_padrao_pct);
        }
        recalcular(true);
      });
    }

    if (btnCalcular) {
      btnCalcular.addEventListener("click", function () {
        recalcular(true);
      });
    }

    if (btnLevar) {
      btnLevar.addEventListener("click", function () {
        const res = recalcular(true);
        const leadTrilha = document.getElementById("lead-trilha");
        const leadMsg = document.getElementById("lead-mensagem");
        const trilhaAtual = selTrilha
          ? selTrilha.value
          : "Automação de Processos & CRM (n8n/IA)";
        if (leadTrilha && Object.prototype.hasOwnProperty.call(TRILHAS_CONSULTORIA, trilhaAtual)) {
          leadTrilha.value = trilhaAtual;
        }
        if (leadMsg && res) {
          leadMsg.value = montarResumoTexto(trilhaAtual, res);
        }
      });
    }

    recalcular(false);
  });
})();
