document.addEventListener('DOMContentLoaded', () => {
    // Multi-File Selection & Accumulation Logic
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const filePreview = document.getElementById('filePreview');
    const browseBtn = document.getElementById('browseBtn');

    // DataTransfer object to store accumulated files across multiple clicks/drops
    let fileBuffer = new DataTransfer();

    if (fileInput) {
        if (dropZone) {
            dropZone.addEventListener('click', (e) => {
                // Prevent clicking on remove buttons from re-opening file dialog
                if (e.target.closest('.file-remove-btn') || e.target.closest('#browseBtn')) return;
                fileInput.click();
            });
        }

        if (browseBtn) {
            browseBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                fileInput.click();
            });
        }

        fileInput.addEventListener('change', () => {
            if (fileInput.files.length > 0) {
                addFilesToBuffer(fileInput.files);
            }
        });

        if (dropZone) {
            ['dragenter', 'dragover'].forEach(eventName => {
                dropZone.addEventListener(eventName, (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    dropZone.classList.add('dragover');
                }, false);
            });

            ['dragleave', 'drop'].forEach(eventName => {
                dropZone.addEventListener(eventName, (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    dropZone.classList.remove('dragover');
                }, false);
            });

            dropZone.addEventListener('drop', (e) => {
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    addFilesToBuffer(files);
                }
            });
        }
    }

    function addFilesToBuffer(newFiles) {
        for (let i = 0; i < newFiles.length; i++) {
            const file = newFiles[i];
            // Avoid duplicate files based on name and size
            let isDuplicate = false;
            for (let j = 0; j < fileBuffer.files.length; j++) {
                if (fileBuffer.files[j].name === file.name && fileBuffer.files[j].size === file.size) {
                    isDuplicate = true;
                    break;
                }
            }
            if (!isDuplicate) {
                fileBuffer.items.add(file);
            }
        }
        syncFileInput();
    }

    function removeFileFromBuffer(index) {
        const newBuffer = new DataTransfer();
        for (let i = 0; i < fileBuffer.files.length; i++) {
            if (i !== index) {
                newBuffer.items.add(fileBuffer.files[i]);
            }
        }
        fileBuffer = newBuffer;
        syncFileInput();
    }

    function syncFileInput() {
        if (!fileInput) return;
        fileInput.files = fileBuffer.files;
        renderFilePreview();
    }

    function renderFilePreview() {
        if (!filePreview) return;
        filePreview.innerHTML = '';

        const count = fileBuffer.files.length;
        if (count === 0) {
            filePreview.style.display = 'none';
            return;
        }

        filePreview.style.display = 'block';

        const summary = document.createElement('p');
        summary.style.fontWeight = '600';
        summary.style.color = '#38bdf8';
        summary.style.marginBottom = '10px';
        summary.textContent = `📚 Selected ${count} resume${count > 1 ? 's' : ''}:`;
        filePreview.appendChild(summary);

        const list = document.createElement('div');
        list.className = 'file-preview-list';

        for (let i = 0; i < count; i++) {
            const file = fileBuffer.files[i];
            const sizeKB = (file.size / 1024).toFixed(1);

            const item = document.createElement('div');
            item.className = 'file-item';

            const nameSpan = document.createElement('span');
            nameSpan.className = 'file-item-name';
            nameSpan.innerHTML = `📄 <strong>${file.name}</strong> <span style="color: var(--text-muted); font-size: 11px;">(${sizeKB} KB)</span>`;

            const removeBtn = document.createElement('button');
            removeBtn.type = 'button';
            removeBtn.className = 'file-remove-btn';
            removeBtn.title = 'Remove file';
            removeBtn.textContent = '×';
            removeBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                removeFileFromBuffer(i);
            });

            item.appendChild(nameSpan);
            item.appendChild(removeBtn);
            list.appendChild(item);
        }

        filePreview.appendChild(list);

        const addMoreBtn = document.createElement('button');
        addMoreBtn.type = 'button';
        addMoreBtn.className = 'btn-secondary';
        addMoreBtn.style.marginTop = '12px';
        addMoreBtn.style.fontSize = '12px';
        addMoreBtn.style.padding = '6px 14px';
        addMoreBtn.innerHTML = '➕ Add Another Resume (One by One)';
        addMoreBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            if (fileInput) fileInput.click();
        });
        filePreview.appendChild(addMoreBtn);
    }

    // Live Search, Filter & Sort Logic
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const filterScore = document.getElementById('filterScore');
    const filterVerdict = document.getElementById('filterVerdict');
    const sortSelect = document.getElementById('sortSelect');
    const applyFilterBtn = document.getElementById('applyFilterBtn');
    const resetFilterBtn = document.getElementById('resetFilterBtn');
    const cardContainer = document.getElementById('resultsContainer');

    function applyFiltersAndSort() {
        if (!cardContainer) return;
        const cards = Array.from(cardContainer.getElementsByClassName('result-card'));

        const searchTerm = searchInput ? searchInput.value.toLowerCase().trim() : '';
        const minScore = filterScore ? parseFloat(filterScore.value) || 0 : 0;
        const selectedVerdict = filterVerdict ? filterVerdict.value.toLowerCase().trim() : 'all';
        const sortValue = sortSelect ? sortSelect.value : 'Highest Score';

        cards.forEach(card => {
            const name = (card.getAttribute('data-name') || '').toLowerCase();
            const score = parseFloat(card.getAttribute('data-score')) || 0;
            const verdict = (card.getAttribute('data-verdict') || '').toLowerCase();

            const matchesSearch = !searchTerm || name.includes(searchTerm);
            const matchesScore = score >= minScore;
            let matchesVerdict = true;
            if (selectedVerdict === 'recommended') {
                matchesVerdict = verdict.includes('recommended') && !verdict.includes('not recommended');
            } else if (selectedVerdict !== 'all') {
                matchesVerdict = verdict.includes(selectedVerdict);
            }

            if (matchesSearch && matchesScore && matchesVerdict) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        });

        // Sorting visible cards
        cards.sort((a, b) => {
            const scoreA = parseFloat(a.getAttribute('data-score')) || 0;
            const scoreB = parseFloat(b.getAttribute('data-score')) || 0;
            const nameA = (a.getAttribute('data-name') || '').toLowerCase();
            const nameB = (b.getAttribute('data-name') || '').toLowerCase();

            if (sortValue === 'Highest Score') return scoreB - scoreA;
            if (sortValue === 'Lowest Score') return scoreA - scoreB;
            if (sortValue === 'Name A-Z') return nameA.localeCompare(nameB);
            return 0;
        });

        cards.forEach(card => cardContainer.appendChild(card));
    }

    function resetFilters() {
        if (searchInput) searchInput.value = '';
        if (filterScore) filterScore.value = '0';
        if (filterVerdict) filterVerdict.value = 'all';
        if (sortSelect) sortSelect.value = 'Highest Score';
        applyFiltersAndSort();
    }

    // Attach Event Listeners
    if (searchInput) searchInput.addEventListener('input', applyFiltersAndSort);
    if (searchBtn) searchBtn.addEventListener('click', applyFiltersAndSort);
    if (filterScore) filterScore.addEventListener('change', applyFiltersAndSort);
    if (filterVerdict) filterVerdict.addEventListener('change', applyFiltersAndSort);
    if (sortSelect) sortSelect.addEventListener('change', applyFiltersAndSort);
    if (applyFilterBtn) applyFilterBtn.addEventListener('click', applyFiltersAndSort);
    if (resetFilterBtn) resetFilterBtn.addEventListener('click', resetFilters);
});

function toggleFilters() {
    const panel = document.getElementById('filterPanel');
    if (panel) {
        panel.classList.toggle('active');
    }
}
