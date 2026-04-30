document.addEventListener('DOMContentLoaded', function() {
    // --- 1. VALIDATION DYNAMIQUE & UX DU FORMULAIRE ---
    const form = document.querySelector('form');
    const especeInput = document.querySelector('input[name="espece"]');
    const etatSanteSelect = document.querySelector('select[name="etat_sante"]');
    const quantiteInput = document.querySelector('input[name="quantite"]');

    // Alerte visuelle si l'état de santé n'est pas "Sain"
    if (etatSanteSelect) {
        etatSanteSelect.addEventListener('change', function() {
            // Supprime l'ancienne alerte si elle existe
            const existingAlert = document.getElementById('health-alert');
            if (existingAlert) existingAlert.remove();

            if (this.value === 'Blessé' || this.value === 'Malade') {
                this.classList.add('border-danger');
                const alertBox = document.createElement('div');
                alertBox.id = 'health-alert';
                alertBox.className = 'alert alert-warning mt-2 small py-2';
                alertBox.innerHTML = `<i class="bi bi-exclamation-triangle"></i> Veuillez décrire les symptômes ou blessures dans les notes.`;
                this.parentElement.appendChild(alertBox);
            } else {
                this.classList.remove('border-danger');
            }
        });
    }

    // --- 2. GESTION DE LA SOUMISSION ---
    if (form) {
        form.addEventListener('submit', function(e) {
            const btn = this.querySelector('button[type="submit"]');
            
            // Vérification de la quantité
            if (parseInt(quantiteInput.value) <= 0) {
                e.preventDefault();
                alert("La quantité observée doit être d'au moins 1.");
                return;
            }

            // UX : Indicateur de chargement pour un aspect professionnel
            btn.disabled = true;
            btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span> Enregistrement en cours...`;
        });
    }

    // --- 3. AUTO-COMPLÉTION (Optionnel) ---
    // On pourrait ajouter ici une logique pour suggérer des noms d'animaux 
    // selon la catégorie sélectionnée.
});