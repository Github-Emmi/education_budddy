// =======================
// Story API Functions
// =======================

// Submit a new story
async function submitStory(title, content) {
  try {
    const resp = await authFetch('stories/', {
      method: 'POST',
      body: JSON.stringify({ title, content })
    });

    const data = await resp.json();

    if (!resp.ok) {
      throw new Error(data.detail || "Failed to submit story");
    }

    // If successful, return the created story object
    return data;

  } catch (error) {
    console.error("Error submitting story:", error);
    alert("❌ Could not submit story. Please try again.");
    throw error;
  }
}

// Trigger sentiment analysis on a story
async function triggerAnalyze(storyId) {
  try {
    const resp = await authFetch(`stories/${storyId}/analyze_sentiment/`, { method: 'POST' });
    const data = await resp.json();

    if (!resp.ok) {
      throw new Error(data.detail || "Failed to start sentiment analysis");
    }

    return data.task_id;

  } catch (error) {
    console.error("Error triggering analysis:", error);
    alert("⚠️ Could not start analysis. Please try again.");
    throw error;
  }
}

// Poll story detail until sentiment is ready
async function pollForStorySentiment(storyId, interval = 2000, timeout = 120000) {
  const start = Date.now();

  while (Date.now() - start < timeout) {
    const resp = await authFetch(`stories/${storyId}/`);
    const payload = await resp.json();

    if (payload.sentiment_label || payload.sentiment_score) {
      return payload;
    }

    await new Promise(r => setTimeout(r, interval));
  }

  throw new Error("Sentiment poll timeout");
}

// =======================
// UI Handlers
// =======================

// Handles the story form submission in story_list.html
async function handleStorySubmit(event) {
  event.preventDefault();

  const title = document.getElementById("story-title").value.trim();
  const content = document.getElementById("story-content").value.trim();

  if (!title || !content) {
    alert("⚠️ Please enter both title and story content.");
    return;
  }

  try {
    const story = await submitStory(title, content);

    // Trigger analysis automatically
    const taskId = await triggerAnalyze(story.id);

    document.getElementById("sentiment-result").textContent = "⏳ Analyzing sentiment...";

    const analyzedStory = await pollForStorySentiment(story.id);

    document.getElementById("sentiment-result").innerHTML =
      `✅ Sentiment: <strong>${analyzedStory.sentiment_label}</strong> (score: ${analyzedStory.sentiment_score})`;

  } catch (error) {
    document.getElementById("sentiment-result").textContent =
      "❌ Error analyzing story. Please try again.";
  }
}
