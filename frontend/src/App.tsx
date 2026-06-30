import { AlertCircle, RefreshCw } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import {
  createReviewFromUrl,
  fetchLlmStatus,
  fetchTaskDetail,
  fetchTasks,
  openReviewStream,
  uploadDiff,
} from "./api/reviewApi";
import { LlmStatusCard } from "./components/LlmStatusCard";
import { HomePage } from "./pages/HomePage";
import { ReviewProgressPage } from "./pages/ReviewProgressPage";
import { ReviewResultPage } from "./pages/ReviewResultPage";
import type { LlmStatus, ReviewLog, ReviewTaskDetail, ReviewTaskSummary, StreamEventPayload } from "./types";

function App() {
  const [tasks, setTasks] = useState<ReviewTaskSummary[]>([]);
  const [activeTaskId, setActiveTaskId] = useState<string | null>(null);
  const [activeTask, setActiveTask] = useState<ReviewTaskDetail | null>(null);
  const [streamLogs, setStreamLogs] = useState<ReviewLog[]>([]);
  const [streamState, setStreamState] = useState("未连接");
  const [llmStatus, setLlmStatus] = useState<LlmStatus | null>(null);
  const [llmStatusLoading, setLlmStatusLoading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const eventSourceRef = useRef<EventSource | null>(null);

  const loadTasks = useCallback(async () => {
    try {
      const data = await fetchTasks();
      setTasks(data);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "历史任务加载失败");
    }
  }, []);

  const loadTaskDetail = useCallback(async (taskId: string) => {
    try {
      const data = await fetchTaskDetail(taskId);
      setActiveTask(data);
      return data;
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "任务详情加载失败");
      return null;
    }
  }, []);

  const loadLlmStatus = useCallback(async (probe = false) => {
    setLlmStatusLoading(true);
    try {
      const data = await fetchLlmStatus(probe);
      setLlmStatus(data);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "大模型状态读取失败");
    } finally {
      setLlmStatusLoading(false);
    }
  }, []);

  const closeStream = useCallback(() => {
    eventSourceRef.current?.close();
    eventSourceRef.current = null;
  }, []);

  const startStream = useCallback(
    (taskId: string) => {
      closeStream();
      setStreamLogs([]);
      setStreamState("已连接");
      eventSourceRef.current = openReviewStream(
        taskId,
        (event: StreamEventPayload) => {
          setStreamLogs((current) => [...current, event]);
          setStreamState(event.step === "final" ? "已完成" : "接收中");
        },
        async () => {
          await loadTaskDetail(taskId);
          await loadTasks();
          setStreamState("已完成");
        },
        (message) => {
          setStreamState("连接异常");
          setError(message);
        },
      );
    },
    [closeStream, loadTaskDetail, loadTasks],
  );

  async function handleAcceptedTask(taskId: string) {
    setActiveTaskId(taskId);
    setActiveTask(null);
    startStream(taskId);
    await loadTasks();
  }

  async function handleSubmitUrl(url: string) {
    setBusy(true);
    setError(null);
    try {
      const accepted = await createReviewFromUrl(url);
      await handleAcceptedTask(accepted.task_id);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "URL 审查任务创建失败");
    } finally {
      setBusy(false);
    }
  }

  async function handleUploadDiff(file: File) {
    setBusy(true);
    setError(null);
    try {
      const accepted = await uploadDiff(file);
      await handleAcceptedTask(accepted.task_id);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "diff 审查任务创建失败");
    } finally {
      setBusy(false);
    }
  }

  async function handleSelectTask(taskId: string) {
    closeStream();
    setActiveTaskId(taskId);
    setStreamLogs([]);
    setStreamState("查看历史");
    await loadTaskDetail(taskId);
  }

  useEffect(() => {
    void loadTasks();
    void loadLlmStatus(false);
    return closeStream;
  }, [closeStream, loadLlmStatus, loadTasks]);

  return (
    <main className="app-shell">
      <div className="topbar">
        <div className="brand-mark">CR</div>
        <div>
          <strong>CodeReview Agent</strong>
          <span>智能代码审查助手</span>
        </div>
        <LlmStatusCard
          status={llmStatus}
          loading={llmStatusLoading}
          onRefresh={() => void loadLlmStatus(false)}
          onProbe={() => void loadLlmStatus(true)}
        />
        <button className="icon-button topbar-action" type="button" onClick={() => void loadTasks()} title="刷新任务">
          <RefreshCw size={18} />
        </button>
      </div>

      {error ? (
        <div className="error-banner">
          <AlertCircle size={18} />
          <span>{error}</span>
          <button type="button" onClick={() => setError(null)}>
            关闭
          </button>
        </div>
      ) : null}

      <HomePage
        busy={busy}
        tasks={tasks}
        activeTaskId={activeTaskId}
        onSubmitUrl={handleSubmitUrl}
        onUploadDiff={handleUploadDiff}
        onRefreshTasks={loadTasks}
        onSelectTask={handleSelectTask}
      />

      <div className="below-grid">
        <ReviewProgressPage
          taskId={activeTaskId}
          task={activeTask}
          streamLogs={streamLogs}
          streamState={streamState}
        />
        <ReviewResultPage task={activeTask} />
      </div>
    </main>
  );
}

export default App;
