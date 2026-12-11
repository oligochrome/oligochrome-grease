(() => {
  'use strict';

  const TOOLBAR_STORAGE_KEY = 'og_editor_toolbar_config_v1';

  const DEFAULT_TOOLBAR_CONFIG = {
    enabled: true,
    labelMode: 'icon-only',
    overflowMode: 'wrap',
    showSeparators: true,
    iconScale: 1.0,
    hiddenItems: {},
    customOrder: []
  };

  const ICONS = {
    save: '<svg viewBox="0 0 24 24"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>',
    saveClose: '<svg viewBox="0 0 24 24"><path d="M15 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10"/><polyline points="10 17 15 12 10 7"/><line x1="15" y1="12" x2="3" y2="12"/></svg>',
    reset: '<svg viewBox="0 0 24 24"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>',
    undo: '<svg viewBox="0 0 24 24"><polyline points="9 14 4 9 9 4"/><path d="M20 20v-7a4 4 0 0 0-4-4H4"/></svg>',
    redo: '<svg viewBox="0 0 24 24"><polyline points="15 14 20 9 15 4"/><path d="M4 20v-7a4 4 0 0 1 4-4h12"/></svg>',
    find: '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    replace: '<svg viewBox="0 0 24 24"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>',
    jump: '<svg viewBox="0 0 24 24"><polyline points="15 10 20 15 15 20"/><path d="M4 4v7a4 4 0 0 0 4 4h12"/></svg>',
    format: '<svg viewBox="0 0 24 24"><line x1="21" y1="6" x2="3" y2="6"/><line x1="15" y1="12" x2="3" y2="12"/><line x1="17" y1="18" x2="3" y2="18"/></svg>',
    lint: '<svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>',
    comment: '<svg viewBox="0 0 24 24"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>',
    export: '<svg viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    delete: '<svg viewBox="0 0 24 24"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>',
    theme: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/></svg>',
    fold: '<svg viewBox="0 0 24 24"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>',
    chevronDown: '<svg viewBox="0 0 24 24"><polyline points="6 9 12 15 18 9"/></svg>',
    settings: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
    defaultAction: '<svg viewBox="0 0 24 24"><polygon points="5 3 19 12 5 21 5 3"/></svg>'
  };

  function matchIcon(label, keyHint = '') {
    const text = `${label} ${keyHint}`.toLowerCase();
    if (text.includes('save') && text.includes('close')) return ICONS.saveClose;
    if (text.includes('save')) return ICONS.save;
    if (text.includes('reset') || text.includes('revert') || text.includes('cancel')) return ICONS.reset;
    if (text.includes('undo')) return ICONS.undo;
    if (text.includes('redo')) return ICONS.redo;
    if (text.includes('replace')) return ICONS.replace;
    if (text.includes('find') || text.includes('search')) return ICONS.find;
    if (text.includes('jump') || text.includes('line')) return ICONS.jump;
    if (text.includes('beautify') || text.includes('format') || text.includes('indent')) return ICONS.format;
    if (text.includes('lint') || text.includes('check') || text.includes('syntax')) return ICONS.lint;
    if (text.includes('comment')) return ICONS.comment;
    if (text.includes('fold')) return ICONS.fold;
    if (text.includes('export') || text.includes('download')) return ICONS.export;
    if (text.includes('delete') || text.includes('remove') || text.includes('trash')) return ICONS.delete;
    if (text.includes('theme')) return ICONS.theme;
    return ICONS.defaultAction;
  }

  function loadToolbarConfig() {
    try {
      const saved = JSON.parse(localStorage.getItem(TOOLBAR_STORAGE_KEY) || '{}');
      return {
        ...DEFAULT_TOOLBAR_CONFIG,
        ...saved,
        hiddenItems: { ...(saved.hiddenItems || {}) },
        customOrder: Array.isArray(saved.customOrder) ? saved.customOrder : []
      };
    } catch {
      return { ...DEFAULT_TOOLBAR_CONFIG };
    }
  }

  function saveToolbarConfig(cfg) {
    try {
      localStorage.setItem(TOOLBAR_STORAGE_KEY, JSON.stringify(cfg));
    } catch (e) {
      console.warn('Oligochrome Grease toolbar: failed to save config', e);
    }
  }

  function mountToolbar(editorContainer) {
    if (!editorContainer || editorContainer.dataset.ogToolbarMounted) return;
    editorContainer.dataset.ogToolbarMounted = '1';

    let config = loadToolbarConfig();
    const tabContent = editorContainer.closest('[name^="tabview_content"]') || editorContainer.parentElement;
    const menuContainer =
      tabContent.querySelector('.editor_menu, .menu, .head_menu, .toolbar') ||
      editorContainer.previousElementSibling;

    const toolbar = document.createElement('div');
    toolbar.className = 'og-quick-toolbar';
    toolbar.setAttribute('role', 'toolbar');
    toolbar.setAttribute('aria-label', 'Oligochrome Grease Quick Toolbar');

    const track = document.createElement('div');
    track.className = 'og-toolbar-track';

    const controls = document.createElement('div');
    controls.className = 'og-toolbar-controls';

    const overflowBtn = document.createElement('button');
    overflowBtn.type = 'button';
    overflowBtn.className = 'og-tb-btn';
    overflowBtn.title = 'More actions';
    overflowBtn.innerHTML = ICONS.chevronDown;
    overflowBtn.hidden = true;

    const overflowPopover = document.createElement('div');
    overflowPopover.className = 'og-popover og-overflow-list';
    overflowPopover.hidden = true;

    const settingsBtn = document.createElement('button');
    settingsBtn.type = 'button';
    settingsBtn.className = 'og-tb-btn';
    settingsBtn.title = 'Customize Quick Toolbar';
    settingsBtn.innerHTML = ICONS.settings;

    const settingsPopover = document.createElement('div');
    settingsPopover.className = 'og-popover';
    settingsPopover.hidden = true;

    const restorePill = document.createElement('button');
    restorePill.type = 'button';
    restorePill.className = 'og-restore-toolbar-pill';
    restorePill.textContent = 'Show Quick Toolbar';
    restorePill.hidden = true;
    document.body.appendChild(restorePill);

    controls.append(overflowBtn, settingsBtn);
    toolbar.append(track, controls, overflowPopover, settingsPopover);
    editorContainer.parentNode.insertBefore(toolbar, editorContainer);

    let discoveredItems = [];

    function discoverMenuItems() {
      const items = [];
      const seen = new Set();

      if (menuContainer) {
        const candidates = menuContainer.querySelectorAll(
          'button, input[type="button"], a, .clickable, [role="menuitem"]'
        );
        candidates.forEach((el, idx) => {
          const label = (el.value || el.textContent || el.title || '').trim();
          if (!label || seen.has(label)) return;
          seen.add(label);
          const id = `menu_${idx}_${label.toLowerCase().replace(/[^a-z0-9]+/g, '_')}`;
          items.push({
            id,
            label,
            title: el.title || label,
            icon: matchIcon(label, el.id || el.className),
            isSave: /save/i.test(label) && !/close/i.test(label),
            action: () => el.click()
          });
        });
      }

      const cmWrapper = editorContainer.querySelector('.CodeMirror');
      const cm = cmWrapper && cmWrapper.CodeMirror;
      if (cm) {
        const extraCommands = [
          { id: 'cmd_undo', label: 'Undo (Ctrl+Z)', cmd: 'undo' },
          { id: 'cmd_redo', label: 'Redo (Ctrl+Y)', cmd: 'redo' },
          { id: 'cmd_find', label: 'Find (Ctrl+F)', cmd: 'find' },
          { id: 'cmd_replace', label: 'Replace (Ctrl+R)', cmd: 'replace' },
          { id: 'cmd_jump', label: 'Jump to Line (Ctrl+J)', cmd: 'jump' },
          { id: 'cmd_format', label: 'Format / Reindent', cmd: 'reindentall' },
          { id: 'cmd_comment', label: 'Toggle Comment', cmd: 'toggleCommentIndented' },
          { id: 'cmd_fold', label: 'Fold All', cmd: 'foldAll' },
          { id: 'cmd_unfold', label: 'Unfold All', cmd: 'unfoldAll' },
          { id: 'cmd_lint', label: 'Syntax Check', cmd: 'performLint' },
          { id: 'cmd_theme', label: 'Next Editor Theme', cmd: 'nextTheme' }
        ];
        extraCommands.forEach((entry) => {
          const shortLabel = entry.label.replace(/\s*\([^)]*\)/, '');
          if (!seen.has(shortLabel)) {
            seen.add(shortLabel);
            items.push({
              id: entry.id,
              label: shortLabel,
              title: entry.label,
              icon: matchIcon(shortLabel, entry.cmd),
              action: () => {
                if (entry.cmd === 'performLint' && cm.performLint) cm.performLint(true);
                else cm.execCommand(entry.cmd);
                cm.focus();
              }
            });
          }
        });

        cm.on('change', () => {
          const dirty = !cm.isClean();
          toolbar.querySelectorAll('[data-is-save="1"]').forEach((btn) => {
            btn.classList.toggle('og-dirty', dirty);
          });
        });
      }

      if (config.customOrder.length) {
        const orderMap = new Map(config.customOrder.map((id, i) => [id, i]));
        items.sort((a, b) => {
          const ia = orderMap.has(a.id) ? orderMap.get(a.id) : 9999;
          const ib = orderMap.has(b.id) ? orderMap.get(b.id) : 9999;
          return ia - ib;
        });
      }

      discoveredItems = items;
    }

    function createButtonElement(item) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'og-tb-btn';
      btn.dataset.itemId = item.id;
      if (item.isSave) btn.dataset.isSave = '1';
      btn.title = item.title;
      btn.innerHTML = `${item.icon}<span class="og-tb-label"></span>`;
      btn.querySelector('.og-tb-label').textContent = item.label;
      btn.style.fontSize = `${(12 * config.iconScale).toFixed(1)}px`;
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        overflowPopover.hidden = true;
        item.action();
      });
      return btn;
    }

    function applyLayoutAndOverflow() {
      toolbar.hidden = !config.enabled;
      restorePill.hidden = config.enabled;
      if (!config.enabled) return;

      toolbar.classList.remove(
        'label-icon-only', 'label-side', 'label-below',
        'overflow-wrap', 'overflow-dropdown', 'overflow-collapse-text',
        'force-icon-only'
      );
      toolbar.classList.add(`label-${config.labelMode}`, `overflow-${config.overflowMode}`);

      overflowPopover.innerHTML = '';
      overflowBtn.hidden = true;
      Array.from(track.children).forEach((el) => {
        el.style.display = '';
      });

      if (config.overflowMode === 'wrap') return;

      if (config.overflowMode === 'collapse-text') {
        if (track.scrollWidth > track.clientWidth + 1) {
          toolbar.classList.add('force-icon-only');
        }
      }

      if (config.overflowMode === 'dropdown' || track.scrollWidth > track.clientWidth + 1) {
        const buttons = Array.from(track.querySelectorAll('.og-tb-btn'));
        let hasOverflow = false;
        buttons.forEach((btn) => {
          if (btn.offsetLeft + btn.offsetWidth > track.clientWidth) {
            btn.style.display = 'none';
            const item = discoveredItems.find((i) => i.id === btn.dataset.itemId);
            if (item) {
              overflowPopover.appendChild(createButtonElement(item));
              hasOverflow = true;
            }
          }
        });
        overflowBtn.hidden = !hasOverflow;
      }
    }

    function renderButtons() {
      track.innerHTML = '';
      let visibleCount = 0;
      discoveredItems.forEach((item) => {
        if (config.hiddenItems[item.id]) return;
        if (config.showSeparators && visibleCount > 0 && visibleCount % 4 === 0) {
          const sep = document.createElement('span');
          sep.className = 'og-tb-separator';
          track.appendChild(sep);
        }
        track.appendChild(createButtonElement(item));
        visibleCount++;
      });
      applyLayoutAndOverflow();
    }

    function renderSettings() {
      settingsPopover.innerHTML = `
        <div class="og-settings-group">
          <span class="og-settings-title">Oligochrome Grease Toolbar Settings</span>
          <label class="og-settings-row">
            <span>Enable Quick Toolbar</span>
            <input type="checkbox" id="og-cfg-enabled" ${config.enabled ? 'checked' : ''}>
          </label>
          <div class="og-settings-row">
            <span>Button Labels</span>
            <select id="og-cfg-label">
              <option value="icon-only" ${config.labelMode === 'icon-only' ? 'selected' : ''}>Icon Only (Hover Name)</option>
              <option value="side" ${config.labelMode === 'side' ? 'selected' : ''}>Text Beside Icon</option>
              <option value="below" ${config.labelMode === 'below' ? 'selected' : ''}>Text Below Icon</option>
            </select>
          </div>
          <div class="og-settings-row">
            <span>When Toolbar Full</span>
            <select id="og-cfg-overflow">
              <option value="wrap" ${config.overflowMode === 'wrap' ? 'selected' : ''}>Additional Toolbar Lines</option>
              <option value="dropdown" ${config.overflowMode === 'dropdown' ? 'selected' : ''}>Dropdown Arrow Menu</option>
              <option value="collapse-text" ${config.overflowMode === 'collapse-text' ? 'selected' : ''}>Collapse to Icons Only</option>
            </select>
          </div>
          <div class="og-settings-row">
            <span>Icon Scale (${Math.round(config.iconScale * 100)}%)</span>
            <input type="range" id="og-cfg-scale" min="0.8" max="1.5" step="0.1" value="${config.iconScale}">
          </div>
          <label class="og-settings-row">
            <span>Group Separators</span>
            <input type="checkbox" id="og-cfg-sep" ${config.showSeparators ? 'checked' : ''}>
          </label>
        </div>
        <div class="og-settings-group">
          <span class="og-settings-title">Visible Buttons &amp; Order</span>
          <div class="og-items-checklist" id="og-cfg-items"></div>
        </div>
      `;

      const list = settingsPopover.querySelector('#og-cfg-items');
      discoveredItems.forEach((item, idx) => {
        const row = document.createElement('div');
        row.className = 'og-check-item';
        const checked = !config.hiddenItems[item.id];
        row.innerHTML = `
          <label class="og-check-left" title="${item.title}">
            <input type="checkbox" data-id="${item.id}" ${checked ? 'checked' : ''}>
            <span>${item.label}</span>
          </label>
          <span class="og-order-btns">
            <button type="button" data-dir="-1" title="Move Up">&#9650;</button>
            <button type="button" data-dir="1" title="Move Down">&#9660;</button>
          </span>
        `;
        row.querySelector('input').addEventListener('change', (e) => {
          if (e.target.checked) delete config.hiddenItems[item.id];
          else config.hiddenItems[item.id] = true;
          saveToolbarConfig(config);
          renderButtons();
        });
        row.querySelectorAll('.og-order-btns button').forEach((btn) => {
          btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const dir = Number(btn.dataset.dir);
            const targetIdx = idx + dir;
            if (targetIdx < 0 || targetIdx >= discoveredItems.length) return;
            const [moved] = discoveredItems.splice(idx, 1);
            discoveredItems.splice(targetIdx, 0, moved);
            config.customOrder = discoveredItems.map((i) => i.id);
            saveToolbarConfig(config);
            renderButtons();
            renderSettings();
          });
        });
        list.appendChild(row);
      });

      settingsPopover.querySelector('#og-cfg-enabled').addEventListener('change', (e) => {
        config.enabled = e.target.checked;
        saveToolbarConfig(config);
        applyLayoutAndOverflow();
      });
      settingsPopover.querySelector('#og-cfg-label').addEventListener('change', (e) => {
        config.labelMode = e.target.value;
        saveToolbarConfig(config);
        applyLayoutAndOverflow();
      });
      settingsPopover.querySelector('#og-cfg-overflow').addEventListener('change', (e) => {
        config.overflowMode = e.target.value;
        saveToolbarConfig(config);
        applyLayoutAndOverflow();
      });
      settingsPopover.querySelector('#og-cfg-scale').addEventListener('input', (e) => {
        config.iconScale = parseFloat(e.target.value) || 1.0;
        saveToolbarConfig(config);
        renderButtons();
      });
      settingsPopover.querySelector('#og-cfg-sep').addEventListener('change', (e) => {
        config.showSeparators = e.target.checked;
        saveToolbarConfig(config);
        renderButtons();
      });
    }

    overflowBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      settingsPopover.hidden = true;
      overflowPopover.hidden = !overflowPopover.hidden;
    });

    settingsBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      overflowPopover.hidden = true;
      if (settingsPopover.hidden) renderSettings();
      settingsPopover.hidden = !settingsPopover.hidden;
    });

    restorePill.addEventListener('click', () => {
      config.enabled = true;
      saveToolbarConfig(config);
      applyLayoutAndOverflow();
    });

    document.addEventListener('click', (e) => {
      if (!toolbar.contains(e.target)) {
        overflowPopover.hidden = true;
        settingsPopover.hidden = true;
      }
    });

    const resizeObserver = new ResizeObserver(() => applyLayoutAndOverflow());
    resizeObserver.observe(toolbar);

    discoverMenuItems();
    renderButtons();
  }

  // =========================================================================
  // Disable External Cloud Sync APIs in Settings UI (Keep Local Repo Sync)
  // =========================================================================

  function hideExternalCloudSyncOptions() {
    if (!location.pathname.endsWith('options.html')) return;
    // Hide external OAuth sync providers (Google Drive, Dropbox, OneDrive, Yandex)
    document.querySelectorAll('select option').forEach((opt) => {
      const val = (opt.value || '').toLowerCase();
      const txt = (opt.textContent || '').toLowerCase();
      if (
        ['drive', 'gdrive', 'dropbox', 'onedrive', 'yandex', 'pastebin', 'chromesync'].some(
          (k) => val.includes(k) || txt.includes(k)
        )
      ) {
        opt.disabled = true;
        opt.hidden = true;
      }
    });
    // Hide external cloud sync containers by key/id
    document.querySelectorAll('[id*="sync_enabled"], [id*="sync_type"], [id*="gd_config"], [id*="db_config"], [id*="od_config"], [id*="ya_config"]').forEach((el) => {
      const row = el.closest('tr, .setting_row, div');
      if (row && !row.dataset.ogCloudHidden) {
        row.dataset.ogCloudHidden = '1';
        row.style.display = 'none';
      }
    });
  }

  // =========================================================================
  // Empty-State Onboarding & Local Server Sync UI (127.0.0.1:8765 -> 8766)
  // =========================================================================

  function computeLineDiff(oldText, newText) {
    const oldLines = (oldText || '').split(/?
/);
    const newLines = (newText || '').split(/?
/);
    const result = [];
    let i = 0;
    let j = 0;
    while (i < oldLines.length || j < newLines.length) {
      if (i < oldLines.length && j < newLines.length && oldLines[i] === newLines[j]) {
        result.push({ type: 'ctx', text: '  ' + oldLines[i] });
        i++;
        j++;
      } else {
        let foundInNew = -1;
        let foundInOld = -1;
        for (let k = 1; k <= 12; k++) {
          if (foundInNew === -1 && j + k < newLines.length && oldLines[i] === newLines[j + k]) foundInNew = j + k;
          if (foundInOld === -1 && i + k < oldLines.length && oldLines[i + k] === newLines[j]) foundInOld = i + k;
        }
        if (foundInNew !== -1 && (foundInOld === -1 || foundInNew - j <= foundInOld - i)) {
          while (j < foundInNew) result.push({ type: 'add', text: '+ ' + newLines[j++] });
        } else if (foundInOld !== -1) {
          while (i < foundInOld) result.push({ type: 'del', text: '- ' + oldLines[i++] });
        } else {
          if (i < oldLines.length) result.push({ type: 'del', text: '- ' + oldLines[i++] });
          if (j < newLines.length) result.push({ type: 'add', text: '+ ' + newLines[j++] });
        }
      }
    }
    return result;
  }

  function showOnboardingModal() {
    if (document.getElementById('og-onboarding-modal')) return;
    if (sessionStorage.getItem('og_onboarding_dismissed') === '1') return;

    const backdrop = document.createElement('div');
    backdrop.id = 'og-onboarding-modal';
    backdrop.className = 'og-modal-backdrop';
    backdrop.innerHTML = `
      <div class="og-modal-card">
        <div class="og-modal-header">
          <span>Welcome to Oligochrome Grease — Get Started</span>
          <button type="button" class="og-btn-secondary" id="og-ob-close">Skip</button>
        </div>
        <div class="og-modal-body">
          <p>No userscripts are currently installed. Import your existing scripts from Tampermonkey, Greasemonkey, or Violentmonkey, or load from your local repository:</p>
          <div class="og-action-grid">
            <button type="button" class="og-action-card" id="og-ob-import-file">
              <strong>Import Backup (.zip / .json / .user.js)</strong>
              <p style="margin:6px 0 0;opacity:0.8;font-size:12px;">Import an exported archive or script files from Tampermonkey, Greasemonkey, or Violentmonkey.</p>
            </button>
            <button type="button" class="og-action-card" id="og-ob-import-url">
              <strong>Import from Local Server / URL</strong>
              <p style="margin:6px 0 0;opacity:0.8;font-size:12px;">Fetch scripts directly from a URL or local repository (127.0.0.1:8765 / 8766).</p>
            </button>
            <button type="button" class="og-action-card" id="og-ob-new-script">
              <strong>Create New Userscript</strong>
              <p style="margin:6px 0 0;opacity:0.8;font-size:12px;">Open the Oligochrome Grease editor with the Quick-Action Toolbar.</p>
            </button>
          </div>
          <input type="file" id="og-ob-file-input" multiple accept=".zip,.json,.js" hidden>
        </div>
      </div>
    `;
    document.body.appendChild(backdrop);

    const closeModal = () => {
      sessionStorage.setItem('og_onboarding_dismissed', '1');
      backdrop.remove();
    };

    backdrop.querySelector('#og-ob-close').addEventListener('click', closeModal);
    backdrop.querySelector('#og-ob-import-file').addEventListener('click', () => {
      backdrop.querySelector('#og-ob-file-input').click();
    });

    backdrop.querySelector('#og-ob-file-input').addEventListener('change', async (e) => {
      const files = Array.from(e.target.files || []);
      if (!files.length) return;
      for (const file of files) {
        const text = await file.text();
        if (file.name.endsWith('.user.js') || file.name.endsWith('.js')) {
          chrome.runtime.sendMessage({ method: 'saveScript', code: text, new_script: true, reload: true });
        } else {
          chrome.runtime.sendMessage({ method: 'importEx', data: text, json: file.name.endsWith('.json'), reload: true });
        }
      }
      closeModal();
      setTimeout(() => location.reload(), 600);
    });

    backdrop.querySelector('#og-ob-import-url').addEventListener('click', () => {
      const url = prompt('Enter userscript or backup URL:', 'http://127.0.0.1:8765/');
      if (url) {
        chrome.runtime.sendMessage({ method: 'importEx', url, reload: true });
        closeModal();
        setTimeout(() => location.reload(), 800);
      }
    });

    backdrop.querySelector('#og-ob-new-script').addEventListener('click', () => {
      closeModal();
      const newTab = document.querySelector('[tvid="new-user-script"]');
      if (newTab) newTab.click();
    });
  }

  function showDiffConfirmModal(proposal) {
    return new Promise((resolve) => {
      const backdrop = document.createElement('div');
      backdrop.className = 'og-modal-backdrop';
      const diffLines = computeLineDiff(proposal.remoteCode, proposal.localCode);
      const diffHtml = diffLines
        .map((line) => {
          const esc = line.text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
          const cls = line.type === 'add' ? 'og-diff-add' : line.type === 'del' ? 'og-diff-del' : 'og-diff-ctx';
          return `<span class="${cls}">${esc || ' '}</span>`;
        })
        .join('');

      backdrop.innerHTML = `
        <div class="og-modal-card">
          <div class="og-modal-header">
            <span>Push Local Update to Server: ${proposal.name}</span>
            <span>Installed v${proposal.localVersion} &gt; Server v${proposal.remoteVersion}</span>
          </div>
          <div class="og-modal-body">
            <div><strong>Target Upload URL:</strong> <code>${proposal.uploadUrl}</code></div>
            <div><strong>Update / Download URL:</strong> <code>${proposal.updateUrl}</code></div>
            <p style="margin:8px 0 4px;">Review differences (<code>-</code> server file, <code>+</code> installed version):</p>
            <div class="og-diff-box">${diffHtml}</div>
          </div>
          <div class="og-modal-footer">
            <button type="button" class="og-btn-secondary" id="og-diff-skip">Skip</button>
            <button type="button" class="og-btn-primary" id="og-diff-confirm">Overwrite Server File &amp; Update URLs</button>
          </div>
        </div>
      `;
      document.body.appendChild(backdrop);

      backdrop.querySelector('#og-diff-skip').addEventListener('click', () => {
        backdrop.remove();
        resolve(false);
      });
      backdrop.querySelector('#og-diff-confirm').addEventListener('click', () => {
        backdrop.remove();
        resolve(true);
      });
    });
  }

  async function processLocalSyncProposals(proposals) {
    if (!Array.isArray(proposals) || !proposals.length) return;
    for (const proposal of proposals) {
      const confirmed = await showDiffConfirmModal(proposal);
      if (confirmed) {
        await new Promise((res) => {
          chrome.runtime.sendMessage({ method: 'ogConfirmPushScript', proposal }, () => res());
        });
      }
    }
  }

  function injectLocalSyncControls() {
    if (!location.pathname.endsWith('options.html')) return;
    if (document.getElementById('og-local-sync-controls')) return;

    const host = document.querySelector('#main_options, .tv_contents, body');
    if (!host) return;

    const bar = document.createElement('div');
    bar.id = 'og-local-sync-controls';
    bar.className = 'og-local-sync-bar';
    bar.innerHTML = `
      <div class="og-local-sync-group">
        <strong>Oligochrome Grease Local Repo Sync (127.0.0.1:8765 &rarr; 8766):</strong>
        <label><input type="checkbox" id="og-opt-auto-push"> Auto-check newer local versions</label>
        <label><input type="checkbox" id="og-opt-auto-publish"> Auto-publish scripts missing URLs</label>
      </div>
      <div class="og-local-sync-group">
        <button type="button" class="og-btn-secondary" id="og-btn-check-push">Check &amp; Push Newer Versions</button>
        <button type="button" class="og-btn-secondary" id="og-btn-publish-missing">Publish Scripts Missing URLs</button>
      </div>
    `;
    host.insertBefore(bar, host.firstChild);

    chrome.storage.local.get(['og_auto_push_enabled', 'og_auto_publish_enabled'], (res) => {
      bar.querySelector('#og-opt-auto-push').checked = res.og_auto_push_enabled !== false;
      bar.querySelector('#og-opt-auto-publish').checked = res.og_auto_publish_enabled !== false;
    });

    bar.querySelector('#og-opt-auto-push').addEventListener('change', (e) => {
      chrome.storage.local.set({ og_auto_push_enabled: e.target.checked });
    });
    bar.querySelector('#og-opt-auto-publish').addEventListener('change', (e) => {
      chrome.storage.local.set({ og_auto_publish_enabled: e.target.checked });
    });

    bar.querySelector('#og-btn-check-push').addEventListener('click', () => {
      chrome.runtime.sendMessage({ method: 'ogRunLocalVersionAudit', manual: true }, (resp) => {
        if (resp && resp.proposals && resp.proposals.length) {
          processLocalSyncProposals(resp.proposals);
        } else {
          alert('Oligochrome Grease: All scripts with 127.0.0.1:8765 updateURLs are up to date.');
        }
      });
    });

    bar.querySelector('#og-btn-publish-missing').addEventListener('click', () => {
      chrome.runtime.sendMessage({ method: 'ogRunMissingUrlPublish', manual: true }, (resp) => {
        const count = (resp && resp.publishedCount) || 0;
        alert(`Oligochrome Grease: Published ${count} script(s) missing downloadURL/updateURL to http://127.0.0.1:8766/.`);
      });
    });
  }

  function checkEmptyStateAndSync() {
    if (!location.pathname.endsWith('options.html')) return;
    chrome.runtime.sendMessage({ method: 'ogGetStartupState' }, (resp) => {
      if (!resp) return;
      if (resp.scriptCount === 0) showOnboardingModal();
      if (resp.proposals && resp.proposals.length) processLocalSyncProposals(resp.proposals);
    });
  }

  const domObserver = new MutationObserver(() => {
    document.querySelectorAll('.CodeMirror-editor').forEach(mountToolbar);
    injectLocalSyncControls();
    hideExternalCloudSyncOptions();
  });

  function init() {
    document.querySelectorAll('.CodeMirror-editor').forEach(mountToolbar);
    injectLocalSyncControls();
    hideExternalCloudSyncOptions();
    checkEmptyStateAndSync();
    if (document.body) {
      domObserver.observe(document.body, { childList: true, subtree: true });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
