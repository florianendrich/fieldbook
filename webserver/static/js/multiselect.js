(function () {
  function initMultiSelect(root) {
    var source = root.querySelector('select.multi-select-source');
    if (!source) return;

    var control = document.createElement('div');
    control.className = 'multi-select-control';

    var chips = document.createElement('div');
    chips.className = 'multi-select-chips';

    var search = document.createElement('input');
    search.type = 'text';
    search.className = 'multi-select-search';
    search.placeholder = root.dataset.placeholder || 'Suchen…';
    search.autocomplete = 'off';

    control.appendChild(chips);
    control.appendChild(search);

    var menu = document.createElement('div');
    menu.className = 'multi-select-menu';
    menu.style.display = 'none';

    root.appendChild(control);
    root.appendChild(menu);

    var options = Array.prototype.slice.call(source.options);

    function refreshChips() {
      chips.innerHTML = '';
      options.forEach(function (opt) {
        if (!opt.selected) return;
        var chip = document.createElement('span');
        chip.className = 'multi-select-chip';

        var label = document.createElement('span');
        label.textContent = opt.text;

        var remove = document.createElement('button');
        remove.type = 'button';
        remove.className = 'multi-select-chip-remove';
        remove.textContent = '×';
        remove.setAttribute('aria-label', 'Entfernen: ' + opt.text);
        remove.addEventListener('click', function (e) {
          e.stopPropagation();
          opt.selected = false;
          refreshChips();
          renderMenu();
        });

        chip.appendChild(label);
        chip.appendChild(remove);
        chips.appendChild(chip);
      });
    }

    function renderMenu() {
      var q = search.value.trim().toLowerCase();
      menu.innerHTML = '';

      if (!options.length) {
        var empty = document.createElement('div');
        empty.className = 'multi-select-empty';
        empty.textContent = 'Noch keine Kontakte angelegt';
        menu.appendChild(empty);
        return;
      }

      var matches = options.filter(function (opt) {
        return opt.text.toLowerCase().indexOf(q) !== -1;
      });

      if (!matches.length) {
        var none = document.createElement('div');
        none.className = 'multi-select-empty';
        none.textContent = 'Keine Treffer';
        menu.appendChild(none);
        return;
      }

      matches.forEach(function (opt) {
        var item = document.createElement('div');
        item.className = 'multi-select-option' + (opt.selected ? ' is-selected' : '');
        item.textContent = opt.text;
        item.addEventListener('mousedown', function (e) {
          e.preventDefault();
          opt.selected = !opt.selected;
          refreshChips();
          renderMenu();
        });
        menu.appendChild(item);
      });
    }

    function open() {
      renderMenu();
      menu.style.display = 'block';
    }

    function close() {
      menu.style.display = 'none';
    }

    control.addEventListener('click', function () {
      search.focus();
    });
    search.addEventListener('focus', open);
    search.addEventListener('input', open);
    search.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') close();
    });

    document.addEventListener('click', function (e) {
      if (!root.contains(e.target)) close();
    });

    refreshChips();
  }

  function initBookerDependent() {
    document.querySelectorAll('[data-booker-dependent]').forEach(function (box) {
      var select = document.getElementById(box.getAttribute('data-booker-dependent'));
      if (!select) return;
      function refresh() {
        box.style.display = select.value ? 'none' : '';
      }
      select.addEventListener('change', refresh);
      refresh();
    });
  }

  function init() {
    document.querySelectorAll('.multi-select').forEach(initMultiSelect);
    initBookerDependent();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
