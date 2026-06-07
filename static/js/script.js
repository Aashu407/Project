/*  JS for Register page */


/* JS for Login Page */

document.addEventListener('DOMContentLoaded', function() {
            function togglePasswordVisibility() {
                const passwordField = document.getElementById('password');
                const toggleIcon = document.getElementById('togglePassword');

                if (passwordField.type === 'password') {
                    passwordField.type = 'text';
                    toggleIcon.classList.remove('fa-eye');
                    toggleIcon.classList.add('fa-eye-slash');
                } else {
                    passwordField.type = 'password';
                    toggleIcon.classList.remove('fa-eye-slash');
                    toggleIcon.classList.add('fa-eye');
                }
            }

            const togglePasswordIcon = document.getElementById('togglePassword');
            if (togglePasswordIcon) {
                togglePasswordIcon.addEventListener('click', togglePasswordVisibility);
            }
        });

/* JS for user dashboard */



/* My booking */


/* Payment Method */
 document.addEventListener('DOMContentLoaded', function() {
    const addNewCardBtn = document.getElementById('add-new-card-btn');
    const addCardFormSection = document.getElementById('add-card-form-section');
    const cancelAddCardBtn = document.getElementById('cancel-add-card-btn');
    const newCardForm = document.getElementById('new-card-form');
    const paymentMethodsContent = document.getElementById('payment-methods-content');
    const cardListContainer = document.getElementById('card-list-container');
    const cardAddFeedback = document.getElementById('card-add-feedback');

    const cardNumberInput = document.getElementById('card-number');
    const expiryInput = document.getElementById('expiry-date');
    const cardTypeInput = document.getElementById('card-type');

    const LOCAL_STORAGE_KEY = 'ashwanika_storedCards';

    function loadCards() {
        const storedCardsJson = localStorage.getItem(LOCAL_STORAGE_KEY);
        return storedCardsJson ? JSON.parse(storedCardsJson) : [];
    }

    function saveCards(cards) {
        localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(cards));
    }

    let storedCards = loadCards();

    function renderCardList() {
        cardListContainer.innerHTML = '';
        if (storedCards.length === 0) {
            cardListContainer.innerHTML = '<p class="text-gray-600 mb-4">No cards added yet.</p>';
        } else {
            storedCards.forEach(card => {
                const cardDiv = document.createElement('div');
                cardDiv.className = 'border-b pb-4 mb-4 flex justify-between items-center';
                cardDiv.innerHTML = `
                    <div>
                        <p class="text-gray-700 font-medium">**** **** **** ${card.lastFour} (${card.type})</p>
                        <p class="text-gray-500 text-sm">Expires ${card.expiry}</p>
                    </div>
                    <div>
                        <button type="button" class="aw-btn aw-btn-secondary aw-btn-sm delete-card-btn" data-card-id="${card.uniqueId}">
                            <i class="fas fa-trash-alt mr-1"></i> Remove
                        </button>
                    </div>
                `;
                cardListContainer.appendChild(cardDiv);
            });

            document.querySelectorAll('.delete-card-btn').forEach(button => {
                button.addEventListener('click', function() {
                    const cardIdToDelete = this.dataset.cardId;
                    removeCard(cardIdToDelete);
                });
            });
        }
    }

    function removeCard(uniqueId) {
        const originalLength = storedCards.length;
        storedCards = storedCards.filter(card => card.uniqueId !== uniqueId);

        if (storedCards.length < originalLength) {
            saveCards(storedCards);
            renderCardList();
            showFeedback('Card removed successfully.', 'success');
        } else {
            showFeedback('Failed to remove card.', 'error');
        }
    }

    function showFeedback(message, type = 'success') {
        cardAddFeedback.textContent = message;
        cardAddFeedback.classList.remove('hidden', 'bg-green-100', 'text-green-800', 'bg-red-100', 'text-red-800', 'bg-yellow-100', 'text-yellow-800');
        if (type === 'success') {
            cardAddFeedback.classList.add('bg-green-100', 'text-green-800');
        } else if (type === 'error') {
            cardAddFeedback.classList.add('bg-red-100', 'text-red-800');
        } else if (type === 'warning') {
            cardAddFeedback.classList.add('bg-yellow-100', 'text-yellow-800');
        }
        setTimeout(() => {
            cardAddFeedback.classList.add('hidden');
        }, 5000);
    }

    renderCardList();

    addNewCardBtn.addEventListener('click', function() {
        paymentMethodsContent.classList.add('hidden'); // Hide content
        addCardFormSection.classList.remove('hidden'); // Show form
        cardAddFeedback.classList.add('hidden');
        newCardForm.reset();
        cardNumberInput.focus();
    });

    cancelAddCardBtn.addEventListener('click', function() {
        addCardFormSection.classList.add('hidden'); // Hide form
        paymentMethodsContent.classList.remove('hidden'); // Show content
        newCardForm.reset();
        cardAddFeedback.classList.add('hidden');
    });

    expiryInput.addEventListener('input', function(e) {
        let value = e.target.value;
        value = value.replace(/\D/g, '');
        if (value.length > 2) {
            value = value.substring(0, 2) + '/' + value.substring(2, 4);
        }
        e.target.value = value;
    });

    cardNumberInput.addEventListener('input', function(e) {
        let value = e.target.value;
        value = value.replace(/\D/g, '');
        value = value.replace(/(.{4})/g, '$1 ').trim();
        e.target.value = value;
    });

    newCardForm.addEventListener('submit', function(e) {
        e.preventDefault();

        if (!newCardForm.checkValidity()) {
            showFeedback('Please fill in all required fields correctly.', 'error');
            newCardForm.reportValidity();
            return;
        }

        const rawCardNumber = document.getElementById('card-number').value.replace(/\s/g, '');
        const cardHolderName = document.getElementById('card-holder-name').value;
        const selectedCardType = cardTypeInput.value;
        const expiryDate = document.getElementById('expiry-date').value;
        const cvv = document.getElementById('cvv').value;
        const saveCard = document.getElementById('save-card').checked;

        const lastFourDigits = rawCardNumber.slice(-4);
        const cardType = selectedCardType || 'Unknown';

        const uniqueId = 'card' + Date.now() + Math.floor(Math.random() * 1000);

        const newCard = {
            uniqueId: uniqueId,
            lastFour: lastFourDigits,
            type: cardType,
            expiry: expiryDate
        };

        if (saveCard) {
            storedCards.push(newCard);
            saveCards(storedCards);
            showFeedback(`Card ending in **** ${lastFourDigits} (${cardType}) added successfully!`, 'success');
        } else {
            showFeedback(`Card details processed (not saved for future use).`, 'warning');
        }

        console.log('New Card Details:', { rawCardNumber, cardHolderName, cardType: selectedCardType, expiryDate, cvv, saveCard });
        console.log('Stored Cards (current session):', storedCards);

        addCardFormSection.classList.add('hidden'); // Hide form
        paymentMethodsContent.classList.remove('hidden'); // Show content
        newCardForm.reset();
        renderCardList();
    });
});




 
/* JS for Home Page Slider*/
document.addEventListener('DOMContentLoaded', () => {
        const sliderData = [
            {
                image: 'static/images/vehicle.png',
                title: 'Welcome to Ashwanika Mobility',
                description: 'Your journey starts here. Discover a modern and seamless travel experience.'
            },
            {
                image: 'static/images/fleet.png',
                title: 'Our Services',
                description: 'Choose from a wide range of vehicles, from daily commutes to long-distance travel.'
            },
            {
                image: 'static/images/slider.png',
                title: 'Expanding Our Fleet: Coming Soon',
                description: 'We\'re excited to announce the future of logistics. Buses and trucks are coming soon.'
            },
            {
                image: 'static/images/offer.png',
                title: '',
                description: ''
            }
        ];

        const slideDuration = 5000;
        const slider = document.getElementById('slider');
        const slidesWrapper = document.getElementById('slides-wrapper');
        const sliderNav = document.getElementById('slider-nav');
        const progressBarFill = document.getElementById('progress-bar-fill');
        let currentIndex = 0;
        let autoSlideInterval;

        // Function to create slide HTML from data
        function createSlides() {
            sliderData.forEach((slide, index) => {
                const slideEl = document.createElement('div');
                slideEl.classList.add('slide');
                slideEl.style.backgroundImage = `url('${slide.image}')`;
                slideEl.innerHTML = `
                    <div class="slide-overlay"></div>
                    <div class="slide-content">
                        <h1 class="slide-title">${slide.title}</h1>
                        <p class="slide-description">${slide.description}</p>
                    </div>
                `;
                slidesWrapper.appendChild(slideEl);

                // Create navigation dot
                const dotLabel = document.createElement('label');
                dotLabel.classList.add('cursor-pointer');
                dotLabel.dataset.index = index;
                sliderNav.appendChild(dotLabel);
            });
        }

        // Function to update the slider's state
        function updateSlider() {
            slidesWrapper.style.transform = `translateX(-${currentIndex * 100}%)`;

            // Update active dot
            document.querySelectorAll('#slider-nav label').forEach((dot, index) => {
                dot.classList.toggle('active', index === currentIndex);
            });
        }

        // Function to reset the progress bar animation
        function resetProgressBar() {
            progressBarFill.style.animation = 'none';
            progressBarFill.offsetHeight;
            progressBarFill.style.animation = `progressBarFill ${slideDuration / 1000}s linear forwards`;
        }

        // Auto-slide functionality
        function startAutoSlide() {
            stopAutoSlide();
            autoSlideInterval = setInterval(() => {
                currentIndex = (currentIndex + 1) % sliderData.length;
                updateSlider();
                resetProgressBar();
            }, slideDuration);
        }

        function stopAutoSlide() {
            clearInterval(autoSlideInterval);
            progressBarFill.style.animationPlayState = 'paused';
        }

        // Event listeners
        slider.addEventListener('mouseenter', stopAutoSlide);
        slider.addEventListener('mouseleave', startAutoSlide);

        sliderNav.addEventListener('click', (e) => {
            if (e.target.tagName === 'LABEL') {
                const newIndex = parseInt(e.target.dataset.index);
                if (newIndex !== currentIndex) {
                    currentIndex = newIndex;
                    updateSlider();
                    stopAutoSlide();
                    resetProgressBar();
                    startAutoSlide();
                }
            }
        });

        // Initial setup
        createSlides();
        updateSlider();
        startAutoSlide();
        resetProgressBar();
    });


/* JS for Header  */
 document.addEventListener('DOMContentLoaded', function() {
    const menuToggle = document.getElementById('menuToggle');
    const mobileSidebar = document.getElementById('mobileSidebar');
    const sidebarOverlay = document.getElementById('sidebarOverlay');
    const mediaQuery = window.matchMedia('(max-width: 1100px)'); 

    function closeSidebar() {
        mobileSidebar.classList.remove('sidebar-open');
        sidebarOverlay.classList.remove('active');
        menuToggle.querySelector('ion-icon').setAttribute('name', 'menu-outline');
        document.body.style.overflow = '';
    }

    function openSidebar() {
        mobileSidebar.classList.add('sidebar-open');
        sidebarOverlay.classList.add('active');
        menuToggle.querySelector('ion-icon').setAttribute('name', 'close-outline');
        document.body.style.overflow = 'hidden';
    }

    function toggleSidebar() {
        if (mobileSidebar.classList.contains('sidebar-open')) {
            closeSidebar();
        } else {
            openSidebar();
        }
    }

    menuToggle.addEventListener('click', toggleSidebar);
    sidebarOverlay.addEventListener('click', closeSidebar);
    
    const sidebarLinks = mobileSidebar.querySelectorAll('a');
    sidebarLinks.forEach(link => {
        link.addEventListener('click', () => {
            closeSidebar();
        });
    });

    let resizeTimer;
    function handleMediaQueryChange(e) {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(() => {
            if (!e.matches) {
                if (mobileSidebar.classList.contains('sidebar-open')) {
                    closeSidebar();
                }
                document.body.style.paddingTop = '80px';
                document.querySelector('.header').style.position = 'fixed';
                document.querySelector('.header').style.boxShadow = '0 2px 10px rgba(0, 0, 0, 0.1)';
            } else {
                document.body.style.paddingTop = '0';
                document.querySelector('.header').style.position = 'static';
                document.querySelector('.header').style.boxShadow = 'none';
            }
        }, 200);
    }

    mediaQuery.addEventListener('change', handleMediaQueryChange);

    handleMediaQueryChange(mediaQuery);
}, false);


