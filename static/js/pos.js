// Arquivo: static/js/pos.js (COMPLETO E FINAL)

document.addEventListener('DOMContentLoaded', () => {
    
    // --- 1. ELEMENTOS DOM ---
    const dataEl = document.getElementById('pos-data');
    if (!dataEl) return; 

    const formPOS = document.getElementById('form-pos');
    
    // Cliente
    const clienteSearchInput = document.getElementById('cliente-search');
    const clienteSearchResults = document.getElementById('cliente-search-results');
    const clienteSelecionadoEl = document.getElementById('cliente-selecionado');
    const clienteIdInput = document.getElementById('cliente-id');
    const btnConsumidorFinal = document.getElementById('btn-consumidor-final');

    // Produto
    const produtoSearchInput = document.getElementById('produto-search');
    const produtoSearchResults = document.getElementById('produto-search-results');

    // Carrinho
    const carrinhoItensEl = document.getElementById('carrinho-itens');
    const carrinhoVazioEl = document.getElementById('carrinho-vazio');
    const carrinhoJsonInput = document.getElementById('carrinho-json');

    // Descontos (NOVO)
    const promoSelectEl = document.getElementById('promo-select');
    const descontoManualInput = document.getElementById('desconto-manual');

    // Totais
    const totalSubtotalEl = document.getElementById('total-subtotal');
    const totalDescontosEl = document.getElementById('total-descontos');
    const totalFinalEl = document.getElementById('total-final');
    // Inputs Hidden (NOVOS)
    const valorBrutoInput = document.getElementById('valor-bruto');
    const valorDescontoInput = document.getElementById('valor-desconto');
    const valorFinalInput = document.getElementById('valor-final');
    
    // Pagamento e Finalizar
    const btnFinalizarVenda = document.getElementById('btn-finalizar-venda');
    const formaPagamentoInputs = document.querySelectorAll('input[name="payment-method"]');
    const formaPagamentoHiddenInput = document.getElementById('forma-pagamento');

    // --- 2. DADOS E ESTADO ---
    let dbProdutos = [];
    let dbClientes = [];
    let dbPromocoes = []; 
    let carrinho = []; 
    let clienteSelecionado = null; 
    let formaPagamentoSelecionada = null; 

    try {
        dbProdutos = JSON.parse(dataEl.dataset.produtos);
        dbClientes = JSON.parse(dataEl.dataset.clientes);
        dbPromocoes = JSON.parse(dataEl.dataset.promocoes);
    } catch (e) {
        console.error("Erro ao carregar dados da loja:", e);
        // O Erro que você viu estava a ser acionado aqui!
        alert("Erro fatal ao carregar dados da loja. Verifique o HTML e o app.py.");
    }

    // --- 3. FUNÇÕES ---

    /** Popula o dropdown de promoções */
    function popularPromocoes() {
        if (!dbPromocoes) return;
        dbPromocoes.forEach(promo => {
            const option = document.createElement('option');
            option.value = promo.id;
            option.textContent = promo.titulo;
            // Guarda os dados da promo no próprio elemento
            option.dataset.tipo = promo.tipo;
            option.dataset.valor = promo.valor;
            option.dataset.categoriaAlvo = promo.id_categoria_alvo;
            promoSelectEl.appendChild(option);
        });
    }

    /** Renderiza o cliente selecionado */
    function renderCliente() {
        if (clienteSelecionado) {
            clienteSelecionadoEl.textContent = `Cliente: ${clienteSelecionado.nome}`;
            clienteIdInput.value = clienteSelecionado.id;
            clienteSearchInput.value = clienteSelecionado.nome;
            clienteSearchResults.innerHTML = '';
        } else {
            clienteSelecionadoEl.textContent = 'Cliente: Consumidor Final';
            clienteIdInput.value = ''; 
            clienteSearchInput.value = '';
            clienteSearchResults.innerHTML = '';
        }
    }

    /** Renderiza o carrinho de compras na tela */
    function renderCarrinho() {
        carrinhoItensEl.innerHTML = ''; 

        if (carrinho.length === 0) {
            carrinhoItensEl.appendChild(carrinhoVazioEl);
        } else {
            carrinho.forEach(item => {
                const itemEl = document.createElement('div');
                itemEl.className = 'p-2 border rounded-lg flex items-center justify-between';
                itemEl.innerHTML = `
                    <div>
                        <p class="font-semibold">${item.nome}</p>
                        <p class="text-sm text-gray-600">R$ ${item.preco.toFixed(2)} x 
                            <input type="number" value="${item.qtd}" min="1" max="${item.estoque}" 
                                   class="w-16 border rounded text-center" 
                                   data-id="${item.id}">
                        </p>
                    </div>
                    <div class="flex items-center space-x-2">
                        <span class="font-bold text-lg">R$ ${(item.qtd * item.preco).toFixed(2)}</span>
                        <button type="button" data-id="${item.id}" class="btn-remover text-red-500 hover:text-red-700">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                `;
                carrinhoItensEl.appendChild(itemEl);
            });
        }
        // A lógica de desconto foi MOVIDA para renderTotais()
        renderTotais();
        carrinhoJsonInput.value = JSON.stringify(carrinho);
    }

    /** Calcula e renderiza os totais (LÓGICA ATUALIZADA) */
    function renderTotais() {
        let subtotal = 0;
        carrinho.forEach(item => {
            subtotal += (item.preco * item.qtd);
        });
        
        // --- NOVA LÓGICA DE DESCONTO ---
        let descontoTotal = 0;
        const descontoManual = parseFloat(descontoManualInput?.value) || 0;
        const promoID = promoSelectEl.value;
        
        if (descontoManual > 0) {
            // Se a Dona deu um desconto manual, ele tem prioridade
            descontoTotal = descontoManual;
            // Desativa o dropdown de promoções
            promoSelectEl.value = 'nenhuma'; 
        } else if (promoID !== 'nenhuma') {
            // Se uma promoção foi selecionada
            const promoOption = promoSelectEl.querySelector(`option[value="${promoID}"]`);
            const tipo = promoOption.dataset.tipo;
            const valor = parseFloat(promoOption.dataset.valor);
            const catAlvo = promoOption.dataset.categoriaAlvo !== 'null' ? parseInt(promoOption.dataset.categoriaAlvo) : null;
            
            if (catAlvo === null) {
                // Promoção para TODA A LOJA
                if (tipo === 'percentual') {
                    descontoTotal = subtotal * (valor / 100);
                } else if (tipo === 'valor_fixo') {
                    descontoTotal = valor;
                }
            } else {
                // Promoção SÓ para uma categoria
                let subtotalCategoria = 0;
                carrinho.forEach(item => {
                    if (item.id_categoria === catAlvo) {
                        subtotalCategoria += (item.preco * item.qtd);
                    }
                });
                
                if (tipo === 'percentual') {
                    descontoTotal = subtotalCategoria * (valor / 100);
                } else if (tipo === 'valor_fixo') {
                    // Aplica desconto fixo se houver itens da categoria
                    descontoTotal = subtotalCategoria > 0 ? valor : 0; 
                }
            }
        }
        // --- FIM DA LÓGICA DE DESCONTO ---

        let totalFinal = subtotal - descontoTotal;
        // Garante que o total não seja negativo
        if (totalFinal < 0) {
            totalFinal = 0;
            descontoTotal = subtotal;
        }
        
        // Atualiza a UI
        totalSubtotalEl.textContent = `R$ ${subtotal.toFixed(2)}`;
        totalDescontosEl.textContent = `- R$ ${descontoTotal.toFixed(2)}`;
        totalFinalEl.textContent = `R$ ${totalFinal.toFixed(2)}`;
        
        // Atualiza os inputs hidden para o app.py
        valorBrutoInput.value = subtotal;
        valorDescontoInput.value = descontoTotal;
        valorFinalInput.value = totalFinal;
    }

    /** Adiciona um produto ao carrinho */
    function adicionarAoCarrinho(produto) {
        const itemExistente = carrinho.find(item => item.id === produto.id);
        
        if (itemExistente) {
            if (itemExistente.qtd < itemExistente.estoque) {
                itemExistente.qtd++;
            } else {
                alert(`Estoque máximo atingido para ${itemExistente.nome} (${itemExistente.estoque} unidades).`);
            }
        } else {
            carrinho.push({
                id: produto.id,
                nome: produto.nome,
                preco: produto.preco_venda,
                custo: produto.preco_custo, // Guarda o custo para o relatório de lucro
                estoque: produto.estoque,
                id_categoria: produto.id_categoria,
                qtd: 1,
            });
        }
        renderCarrinho();
    }

    // --- 4. EVENT LISTENERS ---

    // Busca de Produto
    produtoSearchInput.addEventListener('keyup', (e) => {
        const query = e.target.value.toLowerCase();
        produtoSearchResults.innerHTML = '';
        if (query.length < 2) return;

        const filtrados = dbProdutos.filter(p => 
            p.nome.toLowerCase().includes(query) || 
            (p.sku && p.sku.toLowerCase().includes(query))
        );
        
        if (filtrados.length > 0) {
            const listEl = document.createElement('div');
            listEl.className = 'absolute z-10 w-full bg-white border rounded-b-lg shadow-lg max-h-48 overflow-y-auto';
            filtrados.slice(0, 10).forEach(p => {
                const pEl = document.createElement('div');
                pEl.className = 'p-2 cursor-pointer hover:bg-gray-100';
                pEl.textContent = `${p.nome} (R$ ${p.preco_venda.toFixed(2)}) - Estoque: ${p.estoque}`;
                pEl.addEventListener('click', () => {
                    if (p.estoque > 0) {
                        adicionarAoCarrinho(p);
                        produtoSearchInput.value = '';
                        produtoSearchResults.innerHTML = '';
                    } else {
                        alert(`Produto "${p.nome}" está sem estoque!`);
                    }
                });
                listEl.appendChild(pEl);
            });
            produtoSearchResults.appendChild(listEl);
        }
    });

    // Busca de Cliente
    clienteSearchInput.addEventListener('keyup', (e) => {
        const query = e.target.value.toLowerCase();
        clienteSearchResults.innerHTML = '';
        if (query.length < 2) return;

        const filtrados = dbClientes.filter(c => 
            c.nome.toLowerCase().includes(query) || 
            (c.cpf && c.cpf.includes(query))
        );
        
        if (filtrados.length > 0) {
            const listEl = document.createElement('div');
            listEl.className = 'absolute z-10 w-full bg-white border rounded-b-lg shadow-lg max-h-48 overflow-y-auto';
            filtrados.slice(0, 10).forEach(c => {
                const cEl = document.createElement('div');
                cEl.className = 'p-2 cursor-pointer hover:bg-gray-100';
                cEl.textContent = `${c.nome} - ${c.cpf || 'Sem CPF'}`;
                cEl.addEventListener('click', () => {
                    clienteSelecionado = c;
                    renderCliente();
                });
                listEl.appendChild(cEl);
            });
            clienteSearchResults.appendChild(listEl);
        }
    });

    // Botão Consumidor Final
    btnConsumidorFinal.addEventListener('click', () => {
        clienteSelecionado = null;
        renderCliente();
    });

    // Event Listeners Dinâmicos (Remover / Mudar Qtd)
    carrinhoItensEl.addEventListener('click', (e) => {
        if (e.target.closest('.btn-remover')) {
            const id = e.target.closest('.btn-remover').dataset.id;
            carrinho = carrinho.filter(item => item.id != id);
            renderCarrinho();
        }
    });

    carrinhoItensEl.addEventListener('change', (e) => {
        if (e.target.tagName === 'INPUT' && e.target.type === 'number') {
            const id = e.target.dataset.id;
            let novaQtd = parseInt(e.target.value);
            const item = carrinho.find(i => i.id == id);
            if (novaQtd > item.estoque) {
                alert(`Estoque máximo atingido para ${item.nome} (${item.estoque} unidades).`);
                novaQtd = item.estoque;
                e.target.value = novaQtd;
            }
            if (novaQtd < 1) { novaQtd = 1; e.target.value = 1; }
            item.qtd = novaQtd;
            renderCarrinho();
        }
    });
    
    // Listener Forma de Pagamento
    formaPagamentoInputs.forEach(input => {
        input.addEventListener('change', (e) => {
            formaPagamentoSelecionada = e.target.value;
            formaPagamentoHiddenInput.value = formaPagamentoSelecionada; 
        });
    });

    // *** NOVOS LISTENERS DE DESCONTO ***
    promoSelectEl.addEventListener('change', () => {
        // Se selecionar uma promo, limpa o desconto manual
        if (descontoManualInput) descontoManualInput.value = '';
        renderTotais();
    });
    
    if (descontoManualInput) {
        descontoManualInput.addEventListener('input', () => {
            // Se digitar um desconto manual, limpa a promo
            promoSelectEl.value = 'nenhuma';
            renderTotais();
        });
    }
    // **********************************

    // Submissão do Formulário
    formPOS.addEventListener('submit', (e) => {
        if (carrinho.length === 0) {
            e.preventDefault();
            alert('O carrinho está vazio. Adicione pelo menos um produto.');
            return;
        }
        if (!formaPagamentoSelecionada) {
            e.preventDefault();
            alert('Por favor, selecione uma forma de pagamento.');
            return;
        }
        btnFinalizarVenda.disabled = true;
        btnFinalizarVenda.textContent = 'A processar...';
    });

    // --- 5. INICIALIZAÇÃO ---
    popularPromocoes(); // Preenche o dropdown
    renderCliente(); 
    renderCarrinho(); 
});