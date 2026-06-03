document.addEventListener('DOMContentLoaded', function() {
    // 1. Scroll Animations
    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.15
    };

    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    document.querySelectorAll('.fade-in').forEach(element => {
        observer.observe(element);
    });

    // 2. Music Player Controls
    const musicBtn = document.getElementById('music-btn');
    const bgMusic = document.getElementById('bg-music');
    let isPlaying = false;

    if (musicBtn && bgMusic) {
        // Set initial volume
        bgMusic.volume = 0.3;

        musicBtn.addEventListener('click', () => {
            if (isPlaying) {
                bgMusic.pause();
                musicBtn.textContent = '🎵 Включить музыку';
                isPlaying = false;
            } else {
                bgMusic.play().then(() => {
                    musicBtn.textContent = '⏸️ Выключить музыку';
                    isPlaying = true;
                }).catch(error => {
                    console.log("Audio play failed:", error);
                });
            }
        });
    }

    // 3. Web3Forms Submission Logic
    const form = document.getElementById('rsvpForm');
    const result = document.getElementById('form-result');

    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();

            // Check if access key is set
            const accessKeyInput = form.querySelector('input[name="access_key"]');
            if (accessKeyInput.value === 'YOUR_ACCESS_KEY_HERE') {
                result.innerHTML = "Пожалуйста, укажите ваш Access Key от Web3Forms в HTML коде.";
                result.classList.add("text-red-500");
                return;
            }

            const formData = new FormData(form);
            const object = Object.fromEntries(formData);
            const json = JSON.stringify(object);

            result.style.display = "block";
            result.innerHTML = "Отправка...";
            result.classList.remove("text-red-500", "text-green-500");

            fetch('https://api.web3forms.com/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: json
            })
            .then(async (response) => {
                let json = await response.json();
                if (response.status == 200) {
                    result.innerHTML = "Спасибо! Ваш ответ успешно отправлен.";
                    result.classList.add("text-green-500");
                    form.reset();
                } else {
                    console.log(response);
                    result.innerHTML = json.message;
                    result.classList.add("text-red-500");
                }
            })
            .catch(error => {
                console.log(error);
                result.innerHTML = "Что-то пошло не так. Пожалуйста, попробуйте позже.";
                result.classList.add("text-red-500");
            })
            .then(function() {
                setTimeout(() => {
                    result.style.display = "none";
                }, 5000);
            });
        });
    }
});