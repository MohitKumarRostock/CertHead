/* Retain the table, with its column headings, when the layout stacks on narrow screens. */
(() => {
  function formatPage() {
    for (const table of document.querySelectorAll('.md-typeset table:not([data-ch-grid])')) {
      if (!table.tHead || table.tHead.rows.length !== 1) continue;
      const headings = Array.from(table.tHead.rows[0].cells);
      const rows = Array.from(table.tBodies).flatMap(body => Array.from(body.rows));
      if (rows.some(row => row.cells.length !== headings.length)) continue;
      table.setAttribute('role', 'table');
      for (const heading of headings) {
        heading.scope = 'col';
        heading.setAttribute('role', 'columnheader');
      }
      for (const row of table.rows) row.setAttribute('role', 'row');
      for (const row of rows) {
        for (const [i, cell] of Array.from(row.cells).entries()) {
          const label = document.createElement('span');
          label.className = 'ch-field-label';
          label.setAttribute('aria-hidden', 'true');
          label.textContent = headings[i].textContent.trim();
          cell.setAttribute('role', 'cell');
          cell.prepend(label);
        }
      }
      table.setAttribute('data-ch-grid', '');
    }
    for (const image of document.querySelectorAll('.md-typeset img[src$="/flow.svg"],.md-typeset img[src="flow.svg"],.md-typeset img[src$="/decisions.svg"],.md-typeset img[src="decisions.svg"]')) {
      if (image.closest('picture')) continue;
      const picture = document.createElement('picture');
      picture.className = 'ch-figure';
      const mobile = document.createElement('source');
      mobile.media = '(max-width: 720px)';
      mobile.srcset = image.getAttribute('src').replace(/\.svg$/, '-mobile.svg');
      image.replaceWith(picture);
      picture.append(mobile, image);
    }
  }
  if (typeof document$ !== 'undefined') document$.subscribe(formatPage);
  else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', formatPage);
  else formatPage();
})();
