// Archivo: static/js/main.js

document.addEventListener('DOMContentLoaded', function() {
    const formulario = document.querySelector('form'); 
    const divMensaje = document.getElementById('form-mensaje'); 

    if (formulario && divMensaje) {
        formulario.addEventListener('submit', function(e) {
            e.preventDefault();
            const boton = formulario.querySelector('button[type="submit"]');
            const textoOriginal = boton.innerText;
            boton.innerText = 'Enviando...';
            boton.disabled = true;
            divMensaje.style.display = 'none';
            divMensaje.className = ''; 

            const formData = new FormData(formulario);

            // --- INICIO DE INTEGRACIÓN reCAPTCHA ---
            grecaptcha.ready(function() {
                grecaptcha.execute('6Ldd6QAuAAAAAF6GEli9sNgjjgl6Ohan9-2CnVOw', {action: 'submit'}).then(async function(token) {
                    
                    // Inyectamos el token de seguridad invisible a los datos
                    formData.append('recaptcha_token', token);

                    try {
                        // Enviamos los datos a Python
                        const response = await fetch('/api/contacto', {
                            method: 'POST',
                            body: formData
                        });

                        const data = await response.json();

                        // Si el servidor (Render) responde con un 200 (Éxito)
                        if (response.ok) {
                            divMensaje.innerText = "¡Excelente! Tus datos han sido enviados a Diem Solutions. Nos pondremos en contacto contigo pronto.";
                            divMensaje.className = "text-success";
                            divMensaje.style.display = 'block';
                            
                            boton.innerText = '¡Enviado!';
                            formulario.reset(); 
                            
                            // Temporizador: Desaparece el mensaje tras 4 segundos y resetea el botón
                            setTimeout(() => {
                                divMensaje.style.display = 'none';
                                boton.innerText = textoOriginal;
                                boton.disabled = false;
                            }, 4000);

                        } else {
                            // Si falta algún dato, el correo está mal, o el bot fue bloqueado
                            divMensaje.innerText = "Aviso: " + data.error;
                            divMensaje.className = "text-error";
                            divMensaje.style.display = 'block';
                            
                            boton.innerText = textoOriginal;
                            boton.disabled = false;
                        }
                    } catch (error) {
                        // Si el servidor está caído o no hay internet
                        divMensaje.innerText = "Hubo un problema de red. Por favor, intenta más tarde.";
                        divMensaje.className = "text-error";
                        divMensaje.style.display = 'block';
                        
                        boton.innerText = textoOriginal;
                        boton.disabled = false;
                    }
                });
            });
            // --- FIN DE INTEGRACIÓN reCAPTCHA ---
        });
    }
});

function switchTab(tabId){
    var tabBi = document.getElementById('tab-bi');
    var tabIs = document.getElementById('tab-is');

    if(tabBi && tabIs){
        tabBi.classList.remove('active');
        tabIs.classList.remove('active');
    }

    var selectedTab = document.getElementById('tab-' + tabId);
    if(selectedTab){
        selectedTab.classList.add('active');
    }

    var slider = document.getElementById('plans-slider');
    if(slider){
        if(tabId === 'bi'){
            slider.style.transform = 'translateX(0%)';
        }
        else if(tabId === 'is'){
            slider.style.transform = 'translateX(-50%)';
        }
    }
    else{
        console.error("No se encontro el elemento con ID 'plans-slider'");
    }
}


document.addEventListener('DOMContentLoaded', function() {
    const enlacesInternos = document.querySelectorAll('a[href^="#"]');
    
    enlacesInternos.forEach(enlace => {
        enlace.addEventListener('click', function(e) {
            
            const destino = this.getAttribute('href');
            if (destino === "#" || destino === "") return;
            
            const elementoDestino = document.querySelector(destino);
            
            if (elementoDestino) {
                e.preventDefault(); 
                
                const alturaMenu = 100; 
                const posicionDestino = elementoDestino.getBoundingClientRect().top;
                const posicionInicial = window.pageYOffset;
                const distancia = posicionDestino - alturaMenu;
                const duracion = 800; 
                let tiempoInicio = null;
                
                function easeInOutQuad(t, b, c, d) {
                    t /= d / 2;
                    if (t < 1) return c / 2 * t * t + b;
                    t--;
                    return -c / 2 * (t * (t - 2) - 1) + b;
                }
                
                function animacionScroll(tiempoActual) {
                    if (tiempoInicio === null) tiempoInicio = tiempoActual;
                    const tiempoTranscurrido = tiempoActual - tiempoInicio;
                    
                    const avance = easeInOutQuad(tiempoTranscurrido, posicionInicial, distancia, duracion);
                    window.scrollTo(0, avance);
                    
                    if (tiempoTranscurrido < duracion) {
                        requestAnimationFrame(animacionScroll);
                    }
                }
                
                requestAnimationFrame(animacionScroll);
            }
        });
    });
});

document.getElementById('menu-toggle').addEventListener('click', function() {
    var menu = document.getElementById('nav-menu');
    menu.classList.toggle('mobile-menu-active');
    
    if (menu.classList.contains('mobile-menu-active')) {
        this.innerHTML = '&#10006;'; 
        this.classList.add('menu-open'); 
    } else {
        this.innerHTML = '&#9776;'; 
        this.classList.remove('menu-open');
    }
});

var menuLinks = document.querySelectorAll('#nav-menu .btn');
menuLinks.forEach(function(link) {
    link.addEventListener('click', function() {
        var menu = document.getElementById('nav-menu');
        var toggleBtn = document.getElementById('menu-toggle');
        
        if (menu.classList.contains('mobile-menu-active')) {
            menu.classList.remove('mobile-menu-active');
            toggleBtn.innerHTML = '&#9776;'; 
            toggleBtn.classList.remove('menu-open');
        }
    });
});
