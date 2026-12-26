/* Página inicial: carrossel do hero e trilho de lugares "Onde ir", só com APIs do navegador */

const HERO_DELAY = 6500;
const SWIPE_DISTANCE = 40;

function initHero() {
  const section = document.querySelector('[data-hero]');
  if (!section) return;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const slides = [...section.querySelectorAll('[data-hero-slide]')];
  const dots = [...section.querySelectorAll('[data-hero-dot]')];
  const track = section.querySelector('[data-hero-slides]');
  const pauseBtn = section.querySelector('.hero-pause-btn');
  let current = 0;
  let paused = reduceMotion;
  let onScreen = true;

  // A barra do slide ativo é o próprio relógio: quando a animação termina, troca o slide.
  // Pausar a animação pausa os dois, e o navegador a roda fora da thread principal.
  let clock = null;

  function syncClock() {
    if (!clock) return;
    if (paused || !onScreen) clock.pause();
    else clock.play();
  }

  function startClock() {
    clock?.cancel();
    clock = dots[current]
      .querySelector('.hero-dot-bar > span')
      .animate([{ scale: '0 1' }, { scale: '1 1' }], {
        duration: HERO_DELAY,
        fill: 'forwards',
      });
    clock.onfinish = () => show(current + 1);
    syncClock();
  }

  function show(index) {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      slide.classList.toggle('is-active', i === current);
      slide.inert = i !== current;
    });
    dots.forEach((dot, i) => {
      dot.classList.toggle('is-active', i === current);
      if (i === current) dot.setAttribute('aria-current', 'true');
      else dot.removeAttribute('aria-current');
    });
    startClock();
  }

  dots.forEach((dot, i) => dot.addEventListener('click', () => show(i)));

  section.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') show(current - 1);
    else if (event.key === 'ArrowRight') show(current + 1);
  });

  // Arrastar com o dedo; a rolagem vertical continua do navegador (touch-action: pan-y)
  let startX = null;
  section.addEventListener('pointerdown', event => {
    startX = event.pointerType === 'mouse' ? null : event.clientX;
  });
  section.addEventListener('pointercancel', () => {
    startX = null;
  });
  section.addEventListener('pointerup', event => {
    if (startX === null) return;
    const distance = event.clientX - startX;
    startX = null;
    if (Math.abs(distance) >= SWIPE_DISTANCE) show(current + (distance < 0 ? 1 : -1));
  });

  // Fora da tela o carrossel não gasta nada
  new window.IntersectionObserver(([entry]) => {
    onScreen = entry.isIntersecting;
    syncClock();
  }).observe(section);

  const setPaused = value => {
    paused = value;
    pauseBtn.toggleAttribute('data-paused', paused);
    track.setAttribute('aria-live', paused ? 'polite' : 'off');
    pauseBtn.setAttribute(
      'aria-label',
      paused ? gettext('Retomar apresentação') : gettext('Pausar apresentação')
    );
    syncClock();
  };
  pauseBtn.addEventListener('click', () => setPaused(!paused));

  // Foco pelo teclado para a rotação até a pessoa pedir de novo (padrão WAI-ARIA de carrossel)
  section.addEventListener('focusin', event => {
    if (event.target !== pauseBtn && event.target.matches(':focus-visible')) {
      setPaused(true);
    }
  });

  startClock();
  setPaused(paused);
  if (!reduceMotion) initHeroParallax(section);
}

// O texto sobe e some conforme a página rola para fora do hero
function initHeroParallax(section) {
  const copies = section.querySelectorAll('.hero-copy');
  let ticking = false;
  let last = '';
  const onScroll = () => {
    const progress = Math.min(window.scrollY / section.offsetHeight, 1).toFixed(3);
    if (progress !== last) {
      last = progress;
      copies.forEach(copy => copy.style.setProperty('--hero-scroll', progress));
    }
    ticking = false;
  };
  window.addEventListener(
    'scroll',
    () => {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(onScroll);
      }
    },
    { passive: true }
  );
}

// O trilho rola sozinho (CSS); os botões são para quem usa mouse e só aparecem se sobrar card
function initFeatured() {
  const rail = document.getElementById('featuredRail');
  if (!rail) return;
  const buttons = document.querySelectorAll('[data-rail-step]');

  const update = () => {
    const end = rail.scrollWidth - rail.clientWidth;
    buttons.forEach(button => {
      button.hidden = end <= 1;
      const atEdge =
        button.dataset.railStep === '1'
          ? rail.scrollLeft >= end - 1
          : rail.scrollLeft <= 1;
      button.setAttribute('aria-disabled', String(atEdge));
    });
  };
  buttons.forEach(button =>
    button.addEventListener('click', () => {
      const card = rail.firstElementChild;
      const step = card.nextElementSibling
        ? card.nextElementSibling.offsetLeft - card.offsetLeft
        : rail.clientWidth;
      const smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      rail.scrollBy({
        left: step * Number(button.dataset.railStep),
        behavior: smooth ? 'smooth' : 'auto',
      });
    })
  );
  rail.addEventListener('scroll', update, { passive: true });
  new window.ResizeObserver(update).observe(rail);
}

initHero();
initFeatured();
