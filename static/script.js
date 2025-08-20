// Exemplo: mostrar senha ao clicar duas vezes no campo senha
document.addEventListener('DOMContentLoaded', function() {
    const themeBtn = document.getElementById('theme-toggle');
    // Aplica tema salvo ou padrão
    if(localStorage.getItem('theme') === 'light') {
        document.body.classList.remove('dark');
        document.body.classList.add('light');
    } else {
        document.body.classList.remove('light');
        document.body.classList.add('dark');
    }
    // Alternância de tema
    if (themeBtn) {
        themeBtn.addEventListener('click', function() {
            if(document.body.classList.contains('dark')) {
                document.body.classList.remove('dark');
                document.body.classList.add('light');
                localStorage.setItem('theme', 'light');
            } else {
                document.body.classList.remove('light');
                document.body.classList.add('dark');
                localStorage.setItem('theme', 'dark');
            }
        });
    }
    // Mostrar senha ao clicar duas vezes
    const senhaInput = document.getElementById('senha');
    if (senhaInput) {
        senhaInput.addEventListener('dblclick', function() {
            senhaInput.type = senhaInput.type === 'password' ? 'text' : 'password';
        });
    }
});