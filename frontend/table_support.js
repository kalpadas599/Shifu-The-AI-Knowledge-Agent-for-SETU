// Add this script to your index.html to enable table support
// Insert after the parseMarkdown function

function parseTable(text) {
  const lines = text.split('<br>');
  const processed = [];
  let tableRows = [];
  let inTable = false;
  
  for (let line of lines) {
    const trimmed = line.trim();
    
    // Check if line is a table row
    if (trimmed.includes('|') && trimmed.split('|').length > 2) {
      // Skip separator line (|---|---|)
      if (trimmed.match(/^\|[\s\-:|]+\|$/)) {
        continue;
      }
      
      if (!inTable) {
        inTable = true;
        tableRows = [];
      }
      
      // Parse cells
      const cells = trimmed.split('|')
        .map(c => c.trim())
        .filter(c => c.length > 0);
      
      tableRows.push(cells);
    } else {
      // End of table
      if (inTable && tableRows.length > 0) {
        processed.push(convertToTable(tableRows));
        tableRows = [];
        inTable = false;
      }
      
      if (trimmed) {
        processed.push('<p>' + line + '</p>');
      }
    }
  }
  
  // Handle table at end
  if (inTable && tableRows.length > 0) {
    processed.push(convertToTable(tableRows));
  }
  
  return processed.join('');
}

function convertToTable(rows) {
  if (rows.length === 0) return '';
  
  let html = '<table>';
  
  // First row is header
  html += '<thead><tr>';
  for (let cell of rows[0]) {
    html += '<th>' + cell + '</th>';
  }
  html += '</tr></thead>';
  
  // Remaining rows are body
  if (rows.length > 1) {
    html += '<tbody>';
    for (let i = 1; i < rows.length; i++) {
      html += '<tr>';
      for (let cell of rows[i]) {
        html += '<td>' + cell + '</td>';
      }
      html += '</tr>';
    }
    html += '</tbody>';
  }
  
  html += '</table>';
  return html;
}

// Update parseMarkdown function - replace the bullet points section with:
// Parse markdown tables first
if (text.includes('|')) {
  text = parseTable(text);
} else if (text.includes('- ')) {
  // existing bullet point code...
}
