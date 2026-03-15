import React, { useEffect, useState } from 'react';
import axios from 'axios';

interface ProgressPanelProps {
  batchId: string;
  onComplete: () => void;
}

const ProgressPanel: React.FC<ProgressPanelProps> = ({ batchId, onComplete }) => {
  const [status, setStatus] = useState<any>(null);

  useEffect(() => {
    const pollStatus = async () => {
      try {
        const response = await axios.get(`http://localhost:8000/api/status/${batchId}`);
        setStatus(response.data);
        if (response.data.status === 'completed' || response.data.status === 'failed') {
          onComplete();
          clearInterval(interval);
        }
      } catch (error) {
        console.error('Polling failed', error);
      }
    };

    const interval = setInterval(pollStatus, 2000);
    return () => clearInterval(interval);
  }, [batchId, onComplete]);

  if (!status) return <div>Initializing...</div>;

  const progress = (status.processed_files + status.failed_files) / status.total_files * 100;

  return (
    <div style={{ margin: '20px 0', padding: '15px', border: '1px solid #ddd', borderRadius: '8px' }}>
      <h3>Processing Status</h3>
      <div style={{ width: '100%', backgroundColor: '#eee', borderRadius: '4px', height: '20px' }}>
        <div style={{ width: `${progress}%`, backgroundColor: '#4caf50', height: '100%', borderRadius: '4px', transition: 'width 0.3s' }}></div>
      </div>
      <p>{status.processed_files + status.failed_files} of {status.total_files} files processed</p>
      {status.failed_files > 0 && <p style={{ color: 'red' }}>{status.failed_files} files failed</p>}
    </div>
  );
};

export default ProgressPanel;
