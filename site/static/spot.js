/* Spot the planet (learn/spot-the-planet/): one round at a time, guess, then the answer.
   Without JavaScript every round shows, each with its answer folded in "Show the answer". */
(function () {
  var game = document.getElementById('game');
  if (!game) return;
  var rounds = Array.prototype.slice.call(game.querySelectorAll('.spotround'));
  var bar = game.querySelector('.spotbar');
  var dots = Array.prototype.slice.call(game.querySelectorAll('.spotdots li'));
  var end = document.getElementById('spot-end');
  var cur = 0, right = 0, results = [];
  var WORD = { planet: 'a planet', impostor: 'an impostor' };

  game.classList.add('spot-js');
  bar.hidden = false;

  function say(sel, text) { var el = game.querySelector('[data-spot="' + sel + '"]'); if (el) el.textContent = text; }
  function progress() {
    say('round', cur < rounds.length ? 'Round ' + (cur + 1) + ' of ' + rounds.length : 'All ' + rounds.length + ' rounds played');
    say('score', right + (right === 1 ? ' right' : ' right') + ' so far');
    dots.forEach(function (d, i) {
      d.className = i < results.length ? (results[i] ? 'hit' : 'miss') : (i === cur ? 'now' : '');
    });
  }

  function show(i, focus) {
    cur = i;
    rounds.forEach(function (r, k) { r.hidden = k !== i; });
    end.hidden = i < rounds.length;
    progress();
    var target = i < rounds.length ? rounds[i] : end;
    if (focus) {
      target.scrollIntoView({ block: 'start', behavior: 'smooth' });
      var h = i < rounds.length ? target.querySelector('h2') : end;
      if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
    }
  }

  function reset(r) {
    var reveal = r.querySelector('.spotreveal');
    reveal.open = false;
    reveal.classList.remove('shown', 'got', 'missed');
    r.querySelector('.spotguess').hidden = false;
    r.querySelectorAll('.spotbtn').forEach(function (b) { b.disabled = false; b.removeAttribute('aria-pressed'); });
    r.querySelectorAll('.spotclue').forEach(function (d) { d.open = false; });
    r.querySelector('.spotnext').hidden = true;
  }

  rounds.forEach(function (r, i) {
    var reveal = r.querySelector('.spotreveal');
    var next = r.querySelector('.spotnext');
    reset(r);
    // The answer opens only through a guess; its "Show the answer" fold stays for readers without JavaScript.
    reveal.querySelector('summary').addEventListener('click', function (e) { if (!reveal.classList.contains('shown')) e.preventDefault(); });
    r.querySelectorAll('.spotbtn').forEach(function (b) {
      b.addEventListener('click', function () {
        var guess = b.dataset.guess, truth = r.dataset.answer, ok = guess === truth;
        results[i] = ok;
        if (ok) right += 1;
        r.querySelectorAll('.spotbtn').forEach(function (x) { x.disabled = true; });
        b.setAttribute('aria-pressed', 'true');
        reveal.querySelector('[data-spot="verdict"]').textContent = (ok ? 'Right. ' : 'Not this time. ') +
          'You said ' + WORD[guess] + '; it is ' + WORD[truth] + '.';
        reveal.classList.add('shown', ok ? 'got' : 'missed');
        reveal.open = true;
        next.hidden = false;
        progress();
        var a = reveal.querySelector('.spotanswer');
        a.focus({ preventScroll: true });
        a.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      });
    });
    next.addEventListener('click', function () {
      if (i + 1 < rounds.length) { show(i + 1, true); return; }
      var n = rounds.length;
      say('final', 'You got ' + right + ' of ' + n + ' right.' + (right === n ? ' Every one.' : ''));
      show(n, true);
    });
  });

  end.querySelector('[data-spot="again"]').addEventListener('click', function () {
    right = 0; results = [];
    rounds.forEach(reset);
    show(0, true);
  });

  // A link to #round-N opens that round.
  var m = /^#round-(\d+)$/.exec(location.hash);
  show(m ? Math.min(rounds.length, Math.max(1, +m[1])) - 1 : 0, false);
})();
