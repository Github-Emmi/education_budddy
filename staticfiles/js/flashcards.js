let flashcards = [];
let currentFlashcardIndex = 0;

async function generateFlashcards() {
  const topic = document.getElementById('flashcard-topic').value.trim();
  if (!topic) {
    alert('⚠️ Please enter a topic');
    return;
  }

  try {
    const resp = await authFetch('flashcards/', {
      method: 'POST',
      body: JSON.stringify({ topic })
    });

    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "Failed to generate flashcards");

    flashcards = data.cards;
    currentFlashcardIndex = 0;

    if (flashcards.length > 0) {
      displayCurrentFlashcard();
      showNotification(`✅ Generated ${flashcards.length} flashcards for "${topic}"`, 'success');
    } else {
      showNotification('ℹ️ No flashcards found for this topic.', 'info');
    }

  } catch (error) {
    showNotification('❌ ' + error.message, 'error');
  }
}

function flipCard(card) {
  card.classList.toggle('flipped');
}

function nextFlashcard() {
  if (flashcards.length === 0) {
    alert('Please generate flashcards first');
    return;
  }

  currentFlashcardIndex = (currentFlashcardIndex + 1) % flashcards.length;
  displayCurrentFlashcard();
  document.getElementById('currentFlashcard').classList.remove('flipped');
}

function displayCurrentFlashcard() {
  const current = flashcards[currentFlashcardIndex];
  document.getElementById('flashcard-question').textContent = current.question;
  document.getElementById('flashcard-answer').textContent = current.answer;
}

async function reviewFlashcard(flashcardId) {
  try {
    const resp = await authFetch(`flashcards/${flashcardId}/review/`, { method: "POST" });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "Could not update flashcard");

    showNotification("✅ Flashcard reviewed successfully!", "success");
    location.reload();

  } catch (error) {
    console.error("Review error:", error);
    showNotification("❌ " + error.message, "error");
  }
}

