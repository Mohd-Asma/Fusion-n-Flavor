async function getRecommendations(ingredients) {
  try {
      const response = await fetch('http://127.0.0.1:5000/recommend', {
          method: 'POST',
          headers: {
              'Content-Type': 'application/json',
          },
          body: JSON.stringify({ ingredients: ingredients })
      });

      const data = await response.json();
      console.log(data);
      displayRecommendations(data);
  } catch (error) {
      console.error('Error fetching recommendations:', error);
  }
}

function displayRecommendations(recipes) {
  const recommendationsDiv = document.getElementById('recommendations');
  recommendationsDiv.innerHTML = '';

  if (recipes.length === 0) {
      recommendationsDiv.innerHTML = '<p>No recommendations found.</p>';
      return;
  }

  recipes.forEach(recipe => {
      const recipeCard = document.createElement('div');
      recipeCard.style.background = '#fff';
      recipeCard.style.borderRadius = '10px';
      recipeCard.style.padding = '15px';
      recipeCard.style.margin = '10px auto';
      recipeCard.style.maxWidth = '400px';
      recipeCard.style.boxShadow = '0 4px 8px rgba(0, 0, 0, 0.1)';
      recipeCard.style.animation = 'fadeIn 1s ease-in-out';

      recipeCard.innerHTML = `
          <h3>${recipe['Recipe Name']}</h3>
          <p><strong>Cuisines:</strong> ${recipe.Cuisines}</p>
          <p><strong>Ingredients:</strong> ${recipe.Ingredients}</p>
          <p><strong>Instructions:</strong> ${recipe.Instructions}</p>
          <p><strong>Cook Time:</strong> ${recipe['Cook Time (mins)']} mins</p>
          <p><strong>Serving Size:</strong> ${recipe['Serving Size']}</p>
          <p><strong>Difficulty:</strong> ${recipe['Recipe Difficulty']}</p>
      `;
      recommendationsDiv.appendChild(recipeCard);
  });
}

document.getElementById('recommend-form').addEventListener('submit', function(event) {
  event.preventDefault();
  const ingredients = document.getElementById('ingredients').value;
  getRecommendations(ingredients);
});
