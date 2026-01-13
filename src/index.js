import React from 'react';
import { createRoot } from 'react-dom/client'; // Updated import
import CssBaseline from '@mui/material/CssBaseline';
import { ThemeProvider } from '@mui/material/styles';
import App from './App';
import theme from './theme';

const container = document.querySelector('#root');
const root = createRoot(container); // Create the root first

root.render(
  <ThemeProvider theme={theme}>
    <CssBaseline />
    <App />
  </ThemeProvider>
);
