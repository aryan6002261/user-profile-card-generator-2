(() => {
  const form = document.getElementById("profileForm");
  if (!form) return;

  const bioInput = document.getElementById("bioInput");
  const bioCharCount = document.getElementById("bioCharCount");
  const submitBtn = document.getElementById("submitBtn");
  const submitSpinner = document.getElementById("submitSpinner");
  const submitIcon = document.getElementById("submitIcon");
  const submitBtnText = document.getElementById("submitBtnText");
  const statusAlert = document.getElementById("statusAlert");
  const cardPreviewContainer = document.getElementById("cardPreviewContainer");
  const copyHtmlBtn = document.getElementById("copyHtmlBtn");
  const toggleInspectorBtn = document.getElementById("toggleInspectorBtn");
  const requestPayloadPre = document.getElementById("requestPayloadPre");
  const responsePayloadPre = document.getElementById("responsePayloadPre");
  const fillSampleBtn = document.getElementById("fillSampleBtn");
  const emptyFillSampleBtn = document.getElementById("emptyFillSampleBtn");
  const resetFormBtn = document.getElementById("resetFormBtn");

  const themeToggleBtn = document.getElementById("themeToggleBtn");
  const themeToggleIcon = document.getElementById("themeToggleIcon");
  const themeToggleLabel = document.getElementById("themeToggleLabel");

  const SAMPLE_PROFILE = {
    name: "Aarav Mehta",
    role: "Full-Stack Engineer",
    bio: "Building fast web apps with Python, Flask, and Bootstrap. Passionate about clean APIs, accessible UI, and serverless deployments.",
    image_url: "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?auto=format&fit=crop&w=300&q=80",
    location: "Bengaluru, India",
    website: "https://github.com/aaravmehta",
    skills: "Python, Flask, Bootstrap 5, REST APIs, Vercel",
    theme: "indigo",
  };

  let latestCardHtml = cardPreviewContainer.querySelector(".profile-card")
    ? cardPreviewContainer.innerHTML.trim()
    : "";

  const applyColorTheme = (mode) => {
    document.documentElement.setAttribute("data-bs-theme", mode);
    if (themeToggleIcon && themeToggleLabel) {
      if (mode === "dark") {
        themeToggleIcon.className = "bi bi-sun-fill";
        themeToggleLabel.textContent = "Light";
      } else {
        themeToggleIcon.className = "bi bi-moon-stars-fill";
        themeToggleLabel.textContent = "Dark";
      }
    }
  };

  const savedColorMode = localStorage.getItem("profile-card-color-mode");
  if (savedColorMode === "dark" || savedColorMode === "light") {
    applyColorTheme(savedColorMode);
  }

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-bs-theme") === "dark" ? "dark" : "light";
      const next = current === "dark" ? "light" : "dark";
      localStorage.setItem("profile-card-color-mode", next);
      applyColorTheme(next);
    });
  }

  const updateBioCounter = () => {
    if (!bioInput || !bioCharCount) return;
    const length = bioInput.value.length;
    bioCharCount.textContent = `${length} / 350`;
    bioCharCount.classList.toggle("text-danger", length > 350);
  };

  const wireAvatarFallback = (container) => {
    const img = container.querySelector("[data-avatar-img]");
    const fallback = container.querySelector("[data-avatar-fallback]");
    if (!img || !fallback) return;

    const showFallback = () => {
      img.classList.add("d-none");
      fallback.classList.remove("d-none");
      fallback.classList.add("d-flex");
    };

    img.addEventListener("error", showFallback, { once: true });
    if (img.complete && img.naturalWidth === 0) {
      showFallback();
    }
  };

  const setLoading = (isLoading) => {
    submitBtn.disabled = isLoading;
    submitSpinner.classList.toggle("d-none", !isLoading);
    submitIcon.classList.toggle("d-none", isLoading);
    submitBtnText.textContent = isLoading ? "Generating..." : "Generate Profile Card";
  };

  const clearValidationErrors = () => {
    form.querySelectorAll(".is-invalid").forEach((el) => el.classList.remove("is-invalid"));
    form.querySelectorAll("[data-error-for]").forEach((el) => {
      el.textContent = "";
    });
  };

  const showFieldErrors = (errors) => {
    let firstInvalid = null;
    Object.entries(errors).forEach(([field, message]) => {
      const input = form.querySelector(`[name="${field}"]`);
      const feedback = form.querySelector(`[data-error-for="${field}"]`);
      if (input) {
        input.classList.add("is-invalid");
        if (!firstInvalid) firstInvalid = input;
      }
      if (feedback) {
        feedback.textContent = message;
      }
    });
    if (firstInvalid) {
      firstInvalid.focus();
    }
  };

  const showStatusAlert = (type, title, message) => {
    statusAlert.className = `alert alert-${type} d-flex align-items-center gap-2 mb-3`;
    statusAlert.replaceChildren();

    const icon = document.createElement("i");
    icon.className =
      type === "success"
        ? "bi bi-check-circle-fill flex-shrink-0"
        : "bi bi-exclamation-triangle-fill flex-shrink-0";
    icon.setAttribute("aria-hidden", "true");

    const textSpan = document.createElement("span");
    const strong = document.createElement("strong");
    strong.textContent = title;
    textSpan.append(strong, ` ${message}`);

    statusAlert.append(icon, textSpan);
  };

  const collectFormData = () => {
    const data = new FormData(form);
    return {
      name: data.get("name") || "",
      role: data.get("role") || "",
      bio: data.get("bio") || "",
      image_url: data.get("image_url") || "",
      location: data.get("location") || "",
      website: data.get("website") || "",
      skills: data.get("skills") || "",
      theme: data.get("theme") || "ocean",
    };
  };

  const submitProfile = async () => {
    clearValidationErrors();
    const payload = collectFormData();
    setLoading(true);

    try {
      const response = await fetch("/api/profile", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify(payload),
      });

      const result = await response.json();

      if (!response.ok || !result.ok) {
        showFieldErrors(result.errors || {});
        showStatusAlert(
          "danger",
          `${response.status} Error:`,
          "Please fix the highlighted fields and try again."
        );
        return;
      }

      latestCardHtml = result.card_html || "";
      cardPreviewContainer.innerHTML = latestCardHtml;
      wireAvatarFallback(cardPreviewContainer);

      if (requestPayloadPre) {
        requestPayloadPre.textContent = JSON.stringify(payload, null, 2);
      }
      if (responsePayloadPre) {
        responsePayloadPre.textContent = JSON.stringify(result.profile, null, 2);
      }

      copyHtmlBtn.classList.remove("d-none");
      toggleInspectorBtn.classList.remove("d-none");
      showStatusAlert(
        "success",
        "200 OK:",
        "Profile card formatted on the backend and updated on the frontend."
      );
    } catch (error) {
      showStatusAlert(
        "danger",
        "Network Error:",
        "Unable to reach the backend endpoint. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const populateSample = ({ autoSubmit = false } = {}) => {
    clearValidationErrors();
    form.querySelector('[name="name"]').value = SAMPLE_PROFILE.name;
    form.querySelector('[name="role"]').value = SAMPLE_PROFILE.role;
    form.querySelector('[name="bio"]').value = SAMPLE_PROFILE.bio;
    form.querySelector('[name="image_url"]').value = SAMPLE_PROFILE.image_url;
    form.querySelector('[name="location"]').value = SAMPLE_PROFILE.location;
    form.querySelector('[name="website"]').value = SAMPLE_PROFILE.website;
    form.querySelector('[name="skills"]').value = SAMPLE_PROFILE.skills;
    const themeRadio = form.querySelector(`[name="theme"][value="${SAMPLE_PROFILE.theme}"]`);
    if (themeRadio) themeRadio.checked = true;
    updateBioCounter();
    if (autoSubmit) {
      submitProfile();
    }
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    submitProfile();
  });

  if (bioInput) {
    bioInput.addEventListener("input", updateBioCounter);
    updateBioCounter();
  }

  if (fillSampleBtn) {
    fillSampleBtn.addEventListener("click", () => populateSample({ autoSubmit: false }));
  }

  if (emptyFillSampleBtn) {
    emptyFillSampleBtn.addEventListener("click", () => populateSample({ autoSubmit: true }));
  }

  if (resetFormBtn) {
    resetFormBtn.addEventListener("click", () => {
      form.reset();
      const defaultTheme = form.querySelector('[name="theme"][value="ocean"]');
      if (defaultTheme) defaultTheme.checked = true;
      clearValidationErrors();
      updateBioCounter();
      statusAlert.className = "d-none";
    });
  }

  if (copyHtmlBtn) {
    copyHtmlBtn.addEventListener("click", async () => {
      if (!latestCardHtml) return;
      try {
        await navigator.clipboard.writeText(latestCardHtml);
        copyHtmlBtn.innerHTML = '<i class="bi bi-check2 me-1" aria-hidden="true"></i>Copied!';
        setTimeout(() => {
          copyHtmlBtn.innerHTML = '<i class="bi bi-clipboard me-1" aria-hidden="true"></i>Copy HTML';
        }, 1800);
      } catch {
        showStatusAlert("warning", "Clipboard:", "Could not access clipboard in this browser context.");
      }
    });
  }

  wireAvatarFallback(cardPreviewContainer);
})();
