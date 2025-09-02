let currentQuiz = [];
let currentQuizIndex = 0;
let quizScore = 0;

async function generateQuiz() {
  const topic = document.getElementById('quiz-topic').value.trim();
  if (!topic) {
    alert('⚠️ Please enter a topic');
    return;
  }

  try {
    const resp = await authFetch('quizzes/', {
      method: 'POST',
      body: JSON.stringify({ topic })
    });

    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "Failed to generate quiz");

    currentQuiz = data.questions;
    currentQuizIndex = 0;
    quizScore = 0;

    if (currentQuiz.length > 0) {
      displayCurrentQuestion();
    } else {
      showNotification('ℹ️ No quiz questions found.', 'info');
    }

  } catch (error) {
    showNotification('❌ ' + error.message, 'error');
  }
}

function displayCurrentQuestion() {
  const question = currentQuiz[currentQuizIndex];
  const quizContent = document.getElementById('quiz-content');

  quizContent.innerHTML = `
    <div class="quiz-question">
      Question ${currentQuizIndex + 1} of ${currentQuiz.length}: ${question.question}
    </div>
    <div class="quiz-options">
      ${question.options.map((opt, idx) =>
        `<div class="quiz-option" onclick="selectOption(${idx})">${opt}</div>`
      ).join('')}
    </div>
    <div style="margin-top: 2rem; text-align: center;">
      <button class="btn btn-primary" onclick="submitAnswer()" id="submitBtn" disabled>Submit</button>
    </div>
  `;
}

function selectOption(index) {
  document.querySelectorAll('.quiz-option').forEach(o => o.classList.remove('selected'));
  document.querySelectorAll('.quiz-option')[index].classList.add('selected');
  document.getElementById('submitBtn').disabled = false;
}

function submitAnswer() {
  const selectedOption = document.querySelector('.quiz-option.selected');
  if (!selectedOption) return;

  const selectedIndex = [...document.querySelectorAll('.quiz-option')].indexOf(selectedOption);
  const correctIndex = currentQuiz[currentQuizIndex].correct;

  if (selectedIndex === correctIndex) {
    quizScore++;
    selectedOption.classList.add('correct');
  } else {
    selectedOption.classList.add('incorrect');
    document.querySelectorAll('.quiz-option')[correctIndex].classList.add('correct');
  }

  setTimeout(() => {
    currentQuizIndex++;
    if (currentQuizIndex < currentQuiz.length) {
      displayCurrentQuestion();
    } else {
      showQuizResults();
    }
  }, 1500);
}

function showQuizResults() {
  const quizContent = document.getElementById('quiz-content');
  const percentage = Math.round((quizScore / currentQuiz.length) * 100);

  quizContent.innerHTML = `
    <div class="quiz-score">
      ✅ Quiz complete!<br>
      Score: ${quizScore}/${currentQuiz.length} (${percentage}%)
    </div>
  `;
}
