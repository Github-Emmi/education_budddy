// ======================
// Profile Management
// ======================

// Load current profile data into the form
async function loadProfile() {
  try {
    const resp = await authFetch("auth/profile/");
    const data = await resp.json();

    if (!resp.ok) throw new Error(data.detail || "Failed to load profile");

    // Populate form fields
    document.getElementById("profile-name").value = data.user.username || "";
    document.getElementById("profile-email").value = data.user.email || "";
    if (data.user.education_level) {
      document.getElementById("profile-education").value = data.user.education_level;
    }

    // Update navbar welcome message too
    const welcomeMessage = document.getElementById("welcomeMessage");
    if (welcomeMessage) {
      welcomeMessage.textContent = `Welcome, ${data.user.username}`;
      document.getElementById("authButtons")?.classList.add("hidden");
      document.getElementById("userInfo")?.classList.remove("hidden");
    }

  } catch (error) {
    console.error("Profile load failed:", error);
  }
}

// Submit profile update
async function updateProfile(event) {
  event.preventDefault();

  const username = document.getElementById("profile-name").value.trim();
  const email = document.getElementById("profile-email").value.trim();
  const education = document.getElementById("profile-education").value;

  try {
    const resp = await authFetch("auth/update_profile/", {
      method: "PUT",
      body: JSON.stringify({ username, email, education_level: education })
    });

    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "Failed to update profile");

    // ✅ Update welcome message right away
    const welcomeMessage = document.getElementById("welcomeMessage");
    if (welcomeMessage) {
      welcomeMessage.textContent = `Welcome, ${data.user.username}`;
    }

    // Redirect to confirmation page
    window.location.href = "/auth/profile/update/";

  } catch (error) {
    alert("❌ " + error.message);
  }
}
