// Shared delete confirmation: any <form class="js-confirm-delete" data-confirm="..."> asks first.
document.addEventListener("DOMContentLoaded", () => {
  const modalEl = document.getElementById("confirmDeleteModal");
  if (!modalEl) return;
  const modal = new bootstrap.Modal(modalEl);
  let pendingForm = null;

  document.querySelectorAll("form.js-confirm-delete").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (form.dataset.confirmed === "yes") return;
      e.preventDefault();
      pendingForm = form;
      document.getElementById("confirmDeleteText").textContent =
        form.dataset.confirm || "Are you sure you want to delete this record?";
      modal.show();
    });
  });

  document.getElementById("confirmDeleteBtn").addEventListener("click", () => {
    if (!pendingForm) return;
    pendingForm.dataset.confirmed = "yes";
    modal.hide();
    pendingForm.submit();
  });
});
