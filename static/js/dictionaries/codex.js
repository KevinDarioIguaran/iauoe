(function () {
    var input = document.getElementById('codex-search-input');
    var suggestionsEl = document.getElementById('codex-suggestions');
    var debounceTimer;

    if (!input || !suggestionsEl) return;

    input.addEventListener('input', function () {
        clearTimeout(debounceTimer);
        var query = input.value.trim();
        if (query.length < 2) {
            suggestionsEl.classList.add('hidden');
            suggestionsEl.innerHTML = '';
            return;
        }
        debounceTimer = setTimeout(function () {
            searchCodex(query);
        }, 300);
    });

    input.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            suggestionsEl.classList.add('hidden');
        }
    });

    document.addEventListener('click', function (e) {
        if (!e.target.closest('#codex-search-container')) {
            suggestionsEl.classList.add('hidden');
        }
    });

    function searchCodex(query) {
        var csrfToken = document.getElementById('codex-csrf-token').value;
        fetch(window.location.pathname.replace(/\/$/, '') + 'search/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': csrfToken,
            },
            body: 'q=' + encodeURIComponent(query),
        })
        .then(function (r) { return r.json(); })
        .then(function (data) {
            if (!data.suggestions || data.suggestions.length === 0) {
                suggestionsEl.innerHTML = '<div class="px-4 py-3 text-sm text-[#8B7355]">Sin resultados</div>';
                suggestionsEl.classList.remove('hidden');
                return;
            }
            var html = '';
            for (var i = 0; i < data.suggestions.length; i++) {
                var s = data.suggestions[i];
                var langClass = s.language_code === 'H' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800';
                html += '<li class="px-4 py-3 hover:bg-[#F5F1E8] transition-colors cursor-pointer border-b border-[#E8E0D0] last:border-b-0" onclick="selectCodexResult(' + s.id + ')">';
                html += '<div class="flex items-center gap-3">';
                html += '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-bold ' + langClass + '">' + escapeHtml(s.language) + '</span>';
                html += '<span class="font-bold text-[#2C3E50]">' + escapeHtml(s.strong_number) + '</span>';
                html += '<span class="text-sm text-[#5C4A2A]">' + escapeHtml(s.lemma) + '</span>';
                if (s.transliteration) {
                    html += '<span class="text-sm text-[#8B7355] italic">' + escapeHtml(s.transliteration) + '</span>';
                }
                html += '</div>';
                if (s.grammatical_type) {
                    html += '<div class="flex items-center gap-2 mt-1 ml-10">';
                    html += '<span class="text-xs text-[#8B7355]">' + escapeHtml(s.grammatical_type) + '</span>';
                    if (s.gender) html += '<span class="text-xs text-[#8B7355]">' + escapeHtml(s.gender) + '</span>';
                    if (s.number) html += '<span class="text-xs text-[#8B7355]">' + escapeHtml(s.number) + '</span>';
                    if (s.hebrew_stem) html += '<span class="text-xs text-[#C65D3B] font-medium">' + escapeHtml(s.hebrew_stem) + '</span>';
                    html += '</div>';
                }
                if (s.definitions && s.definitions.length > 0) {
                    html += '<div class="mt-1 ml-10"><p class="text-xs text-[#5C4A2A] line-clamp-1">' + escapeHtml(s.definitions[0].text) + '</p></div>';
                }
                html += '</li>';
            }
            suggestionsEl.innerHTML = html;
            suggestionsEl.classList.remove('hidden');
        });
    }

    function escapeHtml(str) {
        if (!str) return '';
        var div = document.createElement('div');
        div.appendChild(document.createTextNode(str));
        return div.innerHTML;
    }

    window.selectCodexResult = function (id) {
        suggestionsEl.classList.add('hidden');
        window.location.href = window.location.pathname.replace(/\/$/, '') + id + '/';
    };

    window.copyStrongNumber = function () {
        var numberEl = document.querySelector('#codex-search-container + div h2');
        if (numberEl) {
            navigator.clipboard.writeText(numberEl.textContent.trim());
        }
    };

    window.toggleMetadata = function () {
        var content = document.getElementById('metadata-content');
        var chevron = document.getElementById('metadata-chevron');
        if (content && chevron) {
            content.classList.toggle('hidden');
            chevron.classList.toggle('fa-chevron-down');
            chevron.classList.toggle('fa-chevron-up');
        }
    };
})();
