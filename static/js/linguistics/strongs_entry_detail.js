(function () {
    var btn = document.getElementById('copy-btn');
    if (!btn) return;

    btn.addEventListener('click', function () {
        var entryInfo = 'Strong Number: ' + btn.dataset.strong + '\nLemma: ' + btn.dataset.lemma;
        if (btn.dataset.transliteration) entryInfo += '\nTransliteration: ' + btn.dataset.transliteration;
        if (btn.dataset.pronunciation) entryInfo += '\nPronunciation: ' + btn.dataset.pronunciation;
        entryInfo += '\nLanguage: ' + btn.dataset.language;

        if (btn.dataset.definitions) {
            entryInfo += '\n\nDefinitions:\n' + btn.dataset.definitions;
        }
        if (btn.dataset.derivations) {
            entryInfo += '\n\nDerivations:\n' + btn.dataset.derivations;
        }

        navigator.clipboard.writeText(entryInfo).then(function () {
            var original = btn.innerHTML;
            btn.innerHTML = '<i class="fa-solid fa-check mr-2"></i>Copiado!';
            btn.classList.add('bg-green-600', 'hover:bg-green-700');
            btn.classList.remove('bg-[#C65D3B]', 'hover:bg-[#B54D2B]');
            setTimeout(function () {
                btn.innerHTML = original;
                btn.classList.remove('bg-green-600', 'hover:bg-green-700');
                btn.classList.add('bg-[#C65D3B]', 'hover:bg-[#B54D2B]');
            }, 2000);
        });
    });
})();
