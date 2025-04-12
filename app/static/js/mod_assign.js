function handleKeyDown(event) {
    if (event.key === 'Enter') {
        event.preventDefault();
        addToList();
    }
}

function addToList() {
    const visibleInput = document.getElementById('visibleInput');
    const itemValue = visibleInput.value.trim();

    if (itemValue !== '') {
        const hiddenField = document.getElementById('hiddenField');
        let currentItems = hiddenField.value.split(',').filter(item => item !== '');

        if (!currentItems.includes(itemValue)) {
            const listItem = document.createElement('li');
            listItem.textContent = itemValue;

            const deleteButton = document.createElement('button');
            deleteButton.innerText = 'Удалить';
            deleteButton.onclick = () => removeFromList(listItem, itemValue);
            listItem.appendChild(deleteButton);

            document.getElementById('itemList').appendChild(listItem);

            visibleInput.value = '';

            currentItems.push(itemValue);
            hiddenField.value = currentItems.join(',');
            console.log(hiddenField.value)
        } else {
            alert("Такой элемент уже существует!");
        }
    }
}

function removeFromList(listItem, itemValue) {
    const hiddenField = document.getElementById('hiddenField');
    let currentItems = hiddenField.value.split(',').filter(item => item !== '');

    currentItems = currentItems.filter(item => item !== itemValue);
    hiddenField.value = currentItems.join(',');
    console.log(hiddenField.value)
    listItem.remove();
}