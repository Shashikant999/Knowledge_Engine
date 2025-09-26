// Quick test script for GPT-OSS API endpoint
const BASE_URL = 'http://localhost:5001';

async function testGPTOSS() {
    const startTime = Date.now();
    
    try {
        console.log('🚀 Starting GPT-OSS analysis test...');
        console.log('⏰ Start time:', new Date().toISOString());
        
        const response = await fetch(`${BASE_URL}/api/ollama/analyze/0`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        const endTime = Date.now();
        const duration = (endTime - startTime) / 1000;
        
        console.log('✅ GPT-OSS analysis completed successfully!');
        console.log('⏱️  Duration:', duration, 'seconds');
        console.log('📊 Response preview:', data.analysis?.substring(0, 200) + '...');
        
    } catch (error) {
        const endTime = Date.now();
        const duration = (endTime - startTime) / 1000;
        
        console.error('❌ Error:', error.message);
        console.log('⏱️  Failed after:', duration, 'seconds');
    }
}

testGPTOSS();
