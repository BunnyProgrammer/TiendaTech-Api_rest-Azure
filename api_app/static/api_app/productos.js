(() => {
    const app = document.getElementById('product-app');
    const apiUrl = app.dataset.apiUrl;
    const form = document.getElementById('product-form');
    const table = document.getElementById('products-table');
    const jsonOutput = document.getElementById('products-json');
    const feedback = document.getElementById('feedback');
    const idField = document.getElementById('product-id');
    const nameField = document.getElementById('product-name');
    const priceField = document.getElementById('product-price');
    const stockField = document.getElementById('product-stock');
    const csrfToken = form.querySelector('[name=csrfmiddlewaretoken]').value;
    let products = [];

    function showFeedback(message, isError = false) {
        feedback.textContent = message;
        feedback.className = `alert ${isError ? 'alert-danger' : 'alert-success'}`;
    }

    function getErrorMessage(data) {
        if (typeof data.error === 'string') {
            return data.error;
        }
        if (typeof data.detail === 'string') {
            return data.detail;
        }
        return Object.entries(data)
            .map(([field, messages]) => `${field}: ${Array.isArray(messages) ? messages.join(' ') : messages}`)
            .join(' ');
    }

    async function requestApi(url, options = {}) {
        const method = options.method || 'GET';
        const headers = { Accept: 'application/json' };

        if (options.body) {
            headers['Content-Type'] = 'application/json';
        }
        if (method !== 'GET') {
            headers['X-CSRFToken'] = csrfToken;
        }

        const response = await fetch(url, {
            ...options,
            method,
            headers,
            credentials: 'same-origin',
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(getErrorMessage(data) || 'No se pudo completar la solicitud.');
        }
        return data;
    }

    function addCell(row, value) {
        const cell = document.createElement('td');
        cell.textContent = value;
        row.appendChild(cell);
    }

    function renderProducts() {
        table.replaceChildren();

        if (products.length === 0) {
            const row = document.createElement('tr');
            const cell = document.createElement('td');
            cell.colSpan = 5;
            cell.className = 'text-body-secondary';
            cell.textContent = 'Todavía no hay productos.';
            row.appendChild(cell);
            table.appendChild(row);
            return;
        }

        products.forEach((product) => {
            const row = document.createElement('tr');
            addCell(row, product.id);
            addCell(row, product.nombre);
            addCell(row, product.precio);
            addCell(row, product.stock);

            const actions = document.createElement('td');
            const editButton = document.createElement('button');
            editButton.type = 'button';
            editButton.className = 'btn btn-sm btn-outline-primary me-2';
            editButton.dataset.action = 'edit';
            editButton.dataset.id = product.id;
            editButton.textContent = 'Editar';

            const deleteButton = document.createElement('button');
            deleteButton.type = 'button';
            deleteButton.className = 'btn btn-sm btn-outline-danger';
            deleteButton.dataset.action = 'delete';
            deleteButton.dataset.id = product.id;
            deleteButton.textContent = 'Eliminar';

            actions.append(editButton, deleteButton);
            row.appendChild(actions);
            table.appendChild(row);
        });
    }

    async function loadProducts() {
        try {
            products = await requestApi(apiUrl);
            jsonOutput.textContent = JSON.stringify(products, null, 2);
            renderProducts();
        } catch (error) {
            showFeedback(error.message, true);
            table.replaceChildren();
        }
    }

    function resetForm() {
        form.reset();
        idField.value = '';
        stockField.value = '0';
        document.getElementById('form-title').textContent = 'Agregar producto';
        document.getElementById('submit-button').textContent = 'Guardar';
        document.getElementById('cancel-edit').classList.add('d-none');
    }

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        const productId = idField.value;
        const body = JSON.stringify({
            nombre: nameField.value.trim(),
            precio: priceField.value,
            stock: Number(stockField.value),
        });

        try {
            await requestApi(productId ? `${apiUrl}${productId}` : apiUrl, {
                method: productId ? 'PUT' : 'POST',
                body,
            });
            resetForm();
            showFeedback(productId ? 'Producto actualizado.' : 'Producto creado.');
            await loadProducts();
        } catch (error) {
            showFeedback(error.message, true);
        }
    });

    document.getElementById('cancel-edit').addEventListener('click', resetForm);

    table.addEventListener('click', async (event) => {
        const button = event.target.closest('button[data-action]');
        if (!button) {
            return;
        }

        const product = products.find((item) => String(item.id) === button.dataset.id);
        if (!product) {
            return;
        }

        if (button.dataset.action === 'edit') {
            idField.value = product.id;
            nameField.value = product.nombre;
            priceField.value = product.precio;
            stockField.value = product.stock;
            document.getElementById('form-title').textContent = `Editar producto #${product.id}`;
            document.getElementById('submit-button').textContent = 'Actualizar';
            document.getElementById('cancel-edit').classList.remove('d-none');
            nameField.focus();
            return;
        }

        if (!window.confirm(`¿Eliminar el producto "${product.nombre}"?`)) {
            return;
        }

        try {
            await requestApi(`${apiUrl}${product.id}`, { method: 'DELETE' });
            showFeedback('Producto eliminado.');
            await loadProducts();
        } catch (error) {
            showFeedback(error.message, true);
        }
    });

    loadProducts();
})();
