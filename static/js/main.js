function confirmDelete() {
    return confirm("Are you sure you want to delete this?");
}

// Put today's date in date inputs marked with data-today
document.querySelectorAll("input[data-today]").forEach(function (input) {
    input.value = new Date().toLocaleDateString("en-CA");
});