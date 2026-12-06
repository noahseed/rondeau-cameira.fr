const currentYear = new Date().getFullYear();
for (const element of document.querySelectorAll('[data-copyright-year]')) {
  const firstYear = Number(element.textContent);
  if (Number.isInteger(firstYear) && currentYear > firstYear) {
    element.textContent = firstYear + '–' + currentYear;
  }
}
