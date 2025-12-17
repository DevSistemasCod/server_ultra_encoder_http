// @ts-nocheck
function criarGraficos() {
  const canvasUltrassonico = document.getElementById('graficoUltrassonico');
  const canvasEncoder = document.getElementById('graficoEncoder');

  const graficoUltrassonico = new Chart(canvasUltrassonico, {
    type: 'bar',
    data: {
      labels: [], // Tipos de peças (Grande, Média, Pequena)
      datasets: [
        {
          label: 'Peças',
          data: [], // Quantidade de peças
          backgroundColor: [], // Cor de cada tipo
        },
      ],
    },
  });

  const graficoEncoder = new Chart(canvasEncoder, {
    type: 'bar',
    data: {
      labels: ['Contagem'],
      datasets: [
        {
          label: 'Encoder',
          data: [0],
        },
      ],
    },
  });

  iniciarAtualizacao(graficoUltrassonico, graficoEncoder);
}

function iniciarAtualizacao(graficoUltrassonico, graficoEncoder) {
  setInterval(async () => {
    // 1. Faz a requisição HTTP para o ESP32
    const resposta = await fetch('http://10.110.22.5/status');

    // 2. Converte a resposta para JSON
    const dados = await resposta.json();

    // 3. Atualiza o gráfico ultrassônico
    atualizarGraficoUltrassonico(graficoUltrassonico, dados.ultrasonic);

    // 4. Atualiza o gráfico do encoder
    atualizarGraficoEncoder(graficoEncoder, dados.encoder.contagem);
  }, 200);
}

function atualizarGraficoUltrassonico(grafico, dadosUltrassonico) {
  dadosUltrassonico.forEach((peca) => {
    const tipo = peca.tipo;
    const quantidade = peca.quantidade;

    // Verifica se o tipo já existe no gráfico
    const indice = grafico.data.labels.indexOf(tipo);

    if (indice === -1) {
      // Tipo ainda não existe logo cria nova barra
      grafico.data.labels.push(tipo);
      grafico.data.datasets[0].data.push(quantidade);
      grafico.data.datasets[0].backgroundColor.push(obterCorPorTipo(tipo));
    } else {
      // Tipo já existe então apenas atualiza o valor
      grafico.data.datasets[0].data[indice] = quantidade;
    }
  });

  // Aplica as alterações no gráfico
  grafico.update();
}

function atualizarGraficoEncoder(grafico, contagem) {
  grafico.data.datasets[0].data[0] = contagem;
  grafico.update();
}

function obterCorPorTipo(tipo) {
  if (tipo === 'Grande') {
    return '#fcff32';
  }

  if (tipo === 'Media') {
    return '#34e758';
  }

  if (tipo === 'Pequena') {
    return '#ba66f5';
  }

  // Cor padrão caso o tipo não seja conhecido
  return '#999';
}

document.addEventListener('DOMContentLoaded', criarGraficos);
