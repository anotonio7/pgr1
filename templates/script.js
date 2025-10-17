// Script para melhorar a experiência do usuário
document.addEventListener('DOMContentLoaded', function() {
    // Máscaras para campos
    const cnpjInputs = document.querySelectorAll('input[data-mask="cnpj"]');
    const phoneInputs = document.querySelectorAll('input[data-mask="phone"]');
    const cepInputs = document.querySelectorAll('input[data-mask="cep"]');

    // Função para aplicar máscara
    function applyMask(input, pattern) {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            let formattedValue = '';
            
            if (pattern === 'cnpj') {
                if (value.length <= 2) formattedValue = value;
                else if (value.length <= 5) formattedValue = value.replace(/(\d{2})(\d)/, '$1.$2');
                else if (value.length <= 8) formattedValue = value.replace(/(\d{2})(\d{3})(\d)/, '$1.$2.$3');
                else if (value.length <= 12) formattedValue = value.replace(/(\d{2})(\d{3})(\d{3})(\d)/, '$1.$2.$3/$4');
                else formattedValue = value.replace(/(\d{2})(\d{3})(\d{3})(\d{4})(\d)/, '$1.$2.$3/$4-$5');
            }
            else if (pattern === 'phone') {
                if (value.length <= 2) formattedValue = value;
                else if (value.length <= 6) formattedValue = value.replace(/(\d{2})(\d)/, '($1) $2');
                else if (value.length <= 10) formattedValue = value.replace(/(\d{2})(\d{4})(\d)/, '($1) $2-$3');
                else formattedValue = value.replace(/(\d{2})(\d{5})(\d)/, '($1) $2-$3');
            }
            else if (pattern === 'cep') {
                if (value.length <= 5) formattedValue = value;
                else formattedValue = value.replace(/(\d{5})(\d)/, '$1-$2');
            }
            
            e.target.value = formattedValue.substring(0, pattern === 'cnpj' ? 18 : pattern === 'phone' ? 15 : 9);
        });
    }

    // Aplicar máscaras
    cnpjInputs.forEach(input => applyMask(input, 'cnpj'));
    phoneInputs.forEach(input => applyMask(input, 'phone'));
    cepInputs.forEach(input => applyMask(input, 'cep'));

    // Validação de formulário
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            let isValid = true;
            const requiredFields = form.querySelectorAll('[required]');
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.style.borderColor = '#e74c3c';
                    
                    // Adicionar mensagem de erro
                    let errorMsg = field.parentNode.querySelector('.error-message');
                    if (!errorMsg) {
                        errorMsg = document.createElement('span');
                        errorMsg.className = 'error-message';
                        errorMsg.style.color = '#e74c3c';
                        errorMsg.style.fontSize = '0.8em';
                        errorMsg.style.marginTop = '5px';
                        errorMsg.textContent = 'Este campo é obrigatório';
                        field.parentNode.appendChild(errorMsg);
                    }
                } else {
                    field.style.borderColor = '#ddd';
                    const errorMsg = field.parentNode.querySelector('.error-message');
                    if (errorMsg) errorMsg.remove();
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                // Scroll para o primeiro erro
                const firstError = form.querySelector('[required]:invalid');
                if (firstError) {
                    firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    firstError.focus();
                }
                
                // Mostrar alerta
                showAlert('Por favor, preencha todos os campos obrigatórios.', 'error');
            }
        });
    });

    // Função para mostrar alertas
    function showAlert(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        alertDiv.innerHTML = `
            <div class="alert-content">
                <i class="fas fa-${type === 'error' ? 'exclamation-triangle' : 'info-circle'}"></i>
                <div>${message}</div>
            </div>
        `;
        
        document.querySelector('.container').insertBefore(alertDiv, document.querySelector('.container').firstChild);
        
        // Remover após 5 segundos
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }

    // Melhorar UX para selects
    const selects = document.querySelectorAll('select');
    selects.forEach(select => {
        select.addEventListener('change', function() {
            if (this.value) {
                this.style.borderColor = '#27ae60';
            }
        });
    });

    // Loading state para botões de submit
    const submitButtons = document.querySelectorAll('button[type="submit"]');
    submitButtons.forEach(button => {
        button.addEventListener('click', function() {
            if (this.form.checkValidity()) {
                this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processando...';
                this.disabled = true;
            }
        });
    });

    // Tooltips para campos
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', function() {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = this.getAttribute('data-tooltip');
            tooltip.style.position = 'absolute';
            tooltip.style.background = '#2c3e50';
            tooltip.style.color = 'white';
            tooltip.style.padding = '8px 12px';
            tooltip.style.borderRadius = '4px';
            tooltip.style.fontSize = '0.8em';
            tooltip.style.zIndex = '1000';
            tooltip.style.maxWidth = '200px';
            
            document.body.appendChild(tooltip);
            
            const rect = this.getBoundingClientRect();
            tooltip.style.left = rect.left + 'px';
            tooltip.style.top = (rect.top - tooltip.offsetHeight - 5) + 'px';
            
            this._tooltip = tooltip;
        });
        
        element.addEventListener('mouseleave', function() {
            if (this._tooltip) {
                this._tooltip.remove();
                this._tooltip = null;
            }
        });
    });

    // Auto-complete para cidade baseado no estado
    const estadoSelect = document.getElementById('estado');
    const cidadeInput = document.getElementById('cidade');
    
    if (estadoSelect && cidadeInput) {
        estadoSelect.addEventListener('change', function() {
            // Em produção, isso poderia fazer uma requisição para uma API de CEP
            const cidades = {
                'SP': 'São Paulo', 'RJ': 'Rio de Janeiro', 'MG': 'Belo Horizonte',
                'RS': 'Porto Alegre', 'PR': 'Curitiba', 'SC': 'Florianópolis',
                'BA': 'Salvador', 'PE': 'Recife'
            };
            
            if (this.value in cidades) {
                cidadeInput.value = cidades[this.value];
            }
        });
    }

    console.log('Sistema PGR Produção carregado com sucesso!');
});