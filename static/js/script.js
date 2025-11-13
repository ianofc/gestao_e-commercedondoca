/**
 * Função global para confirmar a exclusão.
 * (Adaptada do para "Cliente" em vez de "Aluno")
 */
function confirmDelete(event, nome) {
    // Texto da confirmação alterado
    const confirmacao = confirm(`ATENÇÃO: Você tem certeza que deseja DELETAR o(a) cliente "${nome}"? Todo o histórico de compras será PERDIDO.`);
    if (confirmacao) {
        return true;
    } else {
        event.preventDefault();
        return false;
    }
}

// --- LÓGICA DO DASHBOARD (Adaptada para Dondoca) ---
document.addEventListener('DOMContentLoaded', () => {
    
    const dataElement = document.getElementById('dashboard-data');
    
    // Só executa se estiver na página do dashboard (index.html)
    if (dataElement) {
        
        // 1. Lê os dados a partir dos atributos data-*
        // (Os nomes 'desempenho', 'frequencia', 'situacao' são mantidos
        //  para compatibilidade com os nomes do 'dashboard.html' original)
        const dadosFuncionario = JSON.parse(dataElement.dataset.desempenho);
        const dadosCategoria = JSON.parse(dataElement.dataset.frequencia);
        const dadosTopProdutos = JSON.parse(dataElement.dataset.situacao);

        // 2. Chama as NOVAS funções para construir os gráficos
        renderFuncionarioChart(dadosFuncionario);
        renderCategoriaChart(dadosCategoria);
        renderTopProdutosChart(dadosTopProdutos);
    }
});


/**
 * GRÁFICO 1: GRÁFICO DE BARRAS (Vendas por Funcionário)
 * (Adaptado de 'renderDesempenhoChart')
 * Canvas ID: 'desempenhoChart' (mantido)
 */
function renderFuncionarioChart(dados) {
    const canvas = document.getElementById('desempenhoChart');
    if (canvas) {
        // Verifica se há dados
        if (!dados || dados.length === 0 || dados.every(d => d.valor === 0)) {
            canvas.parentElement.innerHTML = '<p class="text-center text-gray-500 h-full flex items-center justify-center">Nenhuma venda de funcionário registada.</p>';
            return;
        }
        
        // NOSSOS NOVOS DADOS:
        // O app.py vai enviar: [{funcionario: 'Isla', valor: 150.50}, ...]
        const labels = dados.map(item => item.funcionario);
        const data = dados.map(item => item.valor);

        const ctx = canvas.getContext('2d');
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    // Label adaptada
                    label: 'Total Vendido (R$)',
                    data: data,
                    backgroundColor: 'rgba(231, 58, 142, 0.8)', // Cor Dondoca Pink
                    borderColor: 'rgba(231, 58, 142, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true, 
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true, 
                        // Removemos o 'max: 100' pois o valor é em R$
                        ticks: {
                            // Formata o eixo Y para R$
                            callback: function(value) {
                                return 'R$ ' + value.toFixed(2);
                            }
                        }
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }
}

/**
 * GRÁFICO 2: GRÁFICO DE ROSCA (Vendas por Categoria)
 * (Adaptado de 'renderFrequenciaChart')
 * Canvas ID: 'frequenciaChart' (mantido)
 */
function renderCategoriaChart(dados) {
    const canvas = document.getElementById('frequenciaChart');
    if (canvas) {
        // Verifica se há dados
        if (!dados || dados.length === 0 || dados.every(d => d.total === 0)) {
            canvas.parentElement.innerHTML = '<p class="text-center text-gray-500 h-full flex items-center justify-center">Nenhuma venda por categoria registada.</p>';
            return;
        }

        // NOSSOS NOVOS DADOS:
        // O app.py vai enviar: [{categoria: 'Batom', total: 50.00}, ...]
        const labels = dados.map(item => item.categoria);
        const data = dados.map(item => item.total);

        const ctx = canvas.getContext('2d');
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels, // Labels dinâmicas
                datasets: [{
                    data: data, // Data dinâmica
                    // Cores dinâmicas (vamos adicionar algumas)
                    backgroundColor: [
                        'rgba(231, 58, 142, 0.8)',  // Dondoca Pink
                        'rgba(234, 179, 8, 0.8)',   // Dondoca Gold (Amarelo)
                        'rgba(220, 38, 38, 0.8)',   // Vermelho
                        'rgba(22, 163, 74, 0.8)',  // Verde
                        'rgba(59, 130, 246, 0.8)'  // Azul
                    ],
                    borderColor: '#ffffff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                    }
                }
            }
        });
    }
}


/**
 * GRÁFICO 3: GRÁFICO DE ROSCA (Top 5 Produtos)
 * (Adaptado de 'renderSituacaoChart')
 * Canvas ID: 'situacaoChart' (mantido)
 */
function renderTopProdutosChart(dados) {
    const canvas = document.getElementById('situacaoChart');
    if (canvas) {
        // Verifica se há dados
        if (!dados || dados.length === 0 || dados.every(d => d.quantidade === 0)) {
            canvas.parentElement.innerHTML = '<p class="text-center text-gray-500 h-full flex items-center justify-center">Nenhum produto vendido hoje.</p>';
            return;
        }

        // NOSSOS NOVOS DADOS:
        // O app.py vai enviar: [{produto: 'Batom', quantidade: 10}, ...]
        const labels = dados.map(item => item.produto);
        const data = dados.map(item => item.quantidade);

        const ctx = canvas.getContext('2d');
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels, // Labels dinâmicas
                datasets: [{
                    label: 'Quantidade Vendida',
                    data: data, // Data dinâmica
                    backgroundColor: [
                        'rgba(231, 58, 142, 0.8)',  // Dondoca Pink
                        'rgba(234, 179, 8, 0.8)',   // Dondoca Gold (Amarelo)
                        'rgba(220, 38, 38, 0.8)',   // Vermelho
                        'rgba(22, 163, 74, 0.8)',  // Verde
                        'rgba(59, 130, 246, 0.8)'  // Azul
                    ],
                    borderColor: '#ffffff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' }
                }
            }
        });
    }
}