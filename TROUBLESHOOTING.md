# Troubleshooting Guide

## Common Issues and Solutions

### 1. "Failed to fetch" Error When Uploading Files

**Symptoms:**
- File upload fails with "Failed to fetch" error
- Need to select file twice
- Backend not responding

**Solutions:**

1. **Check if backend is running:**
   ```bash
   curl http://localhost:5001/health
   ```
   Should return: `{"status": "healthy", "message": "AI Research Assistant is running"}`

2. **Start the backend:**
   ```bash
   python run.py
   ```

3. **Check browser console for errors:**
   - Open browser developer tools (F12)
   - Look for network errors in Console tab

4. **Verify port configuration:**
   - Backend should run on port 5001
   - Frontend should connect to `http://localhost:5001`

### 2. API Key Configuration Issues

**Symptoms:**
- Upload fails with embedding generation errors
- "Error code: 400" messages

**Solutions:**

1. **Set up environment variables:**
   ```bash
   python setup_env.py
   ```

2. **Or manually create .env file:**
   ```bash
   # For OpenAI Direct
   echo "OPENAI_API_KEY=your-api-key-here" > .env
   
   # For Azure OpenAI
   echo "AZURE_OPENAI_ENDPOINT=your-endpoint" > .env
   echo "AZURE_OPENAI_API_KEY=your-api-key" > .env
   ```

3. **Verify API key is valid:**
   - Check your OpenAI account
   - Ensure you have sufficient credits

### 3. File Upload Issues

**Symptoms:**
- Need to select file multiple times
- File input not responding

**Solutions:**

1. **Clear browser cache and reload**
2. **Try different browser**
3. **Check file size (max 50MB)**
4. **Ensure file is valid PDF**

### 4. CORS Issues

**Symptoms:**
- Network errors in browser console
- "Access-Control-Allow-Origin" errors

**Solutions:**

1. **Backend CORS is already configured**
2. **Ensure frontend is opened via file:// protocol**
3. **Check that backend is running on correct port**

### 5. Dependencies Issues

**Symptoms:**
- Import errors when starting backend
- Missing module errors

**Solutions:**

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Check Python version (3.8+ required):**
   ```bash
   python --version
   ```

## Debug Steps

1. **Check backend logs:**
   - Look for error messages in terminal where `python run.py` is running

2. **Check browser console:**
   - Open developer tools (F12)
   - Look for JavaScript errors

3. **Test API endpoints:**
   ```bash
   python test_upload.py
   ```

4. **Verify file structure:**
   ```bash
   ls -la data/
   ls -la frontend/
   ```

## Getting Help

If you're still experiencing issues:

1. Check the browser console for specific error messages
2. Look at the backend terminal output for error details
3. Ensure all environment variables are properly set
4. Try restarting both the backend and browser 