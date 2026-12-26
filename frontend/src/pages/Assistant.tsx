import React, { useState } from 'react';
import { useSearchParams, useOutletContext } from 'react-router-dom';
import { Bot, Send, Sparkles, FileCheck, ExternalLink } from 'lucide-react';
import { aiApi } from '../services/api';

export const Assistant: React.FC = () => {
  const { setSelectedEvidenceId } = useOutletContext<{
    setSelectedEvidenceId?: (id: string) => void;
  }>();
  const [searchParams] = useSearchParams();
  const initialEntity = searchParams.get('entity') || 'P014';
  const initialCase = searchParams.get('case') || 'CASE-2026-001';

  const [entityId, setEntityId] = useState(initialEntity);
  const [caseId, setCaseId] = useState(initialCase);
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);

  const [messages, setMessages] = useState<Array<{
    role: 'user' | 'assistant';
    content: string;
    citations?: string[];
    grounded_entities?: string[];
  }>>([
    {
      role: 'assistant',
      content: `## Grounded Intelligence Decision Support\n\nWelcome to the AI Investigation Assistant. I am strictly grounded in the synthetic knowledge graph and verified evidence records.\n\nSelect an Entity (e.g. \`P014\`, \`P001\`, \`P025\`) or Case (\`CASE-2026-001\`) and ask any question regarding observed connections, timelines, or potential anomalies.`,
      citations: ['CASE-2026-001', 'CDR-10001']
    }
  ]);

  const quickQuestions = [
    "What are the strongest observed connections?",
    "Which communities is this entity connected to?",
    "What unusual activity was detected?",
    "Summarize the available evidence.",
    "What locations are associated with this person?",
    "What financial transactions are on record?",
  ];

  const handleSend = async (qText?: string) => {
    const textToSend = qText || question;
    if (!textToSend.trim()) return;

    const userMsg = { role: 'user' as const, content: textToSend };
    setMessages(prev => [...prev, userMsg]);
    setQuestion('');
    setLoading(true);

    try {
      const res = await aiApi.query({
        question: textToSend,
        entity_id: entityId.trim().toUpperCase() || undefined,
        case_id: caseId.trim().toUpperCase() || undefined
      });

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: res.answer,
        citations: res.evidence_citations,
        grounded_entities: res.grounded_entities
      }]);
    } catch (e) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: "Error querying intelligence database. Please check your network connection.",
      }]);
    } finally {
      setLoading(false);
    }
  };

  /** Render markdown with ## / ### headings, **bold**, `code`, bullet lists */
  const renderMarkdown = (text: string): React.ReactNode[] => {
    const lines = text.split('\n');
    const elements: React.ReactNode[] = [];
    let key = 0;

    const renderInline = (line: string): React.ReactNode[] => {
      const parts = line.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
      return parts.map((part, i) => {
        if (part.startsWith('**') && part.endsWith('**'))
          return <strong key={i} className="text-slate-100 font-semibold">{part.slice(2, -2)}</strong>;
        if (part.startsWith('`') && part.endsWith('`'))
          return <code key={i} className="px-1 py-0.5 rounded bg-slate-800 text-cyan-300 font-mono text-[10px]">{part.slice(1, -1)}</code>;
        return <span key={i}>{part}</span>;
      });
    };

    for (const line of lines) {
      if (line.startsWith('## ')) {
        elements.push(
          <h2 key={key++} className="text-sm font-bold text-cyan-300 mt-3 mb-1 border-b border-slate-700 pb-1">
            {line.slice(3)}
          </h2>
        );
      } else if (line.startsWith('### ')) {
        elements.push(
          <h3 key={key++} className="text-xs font-semibold text-cyan-200 mt-2 mb-0.5 uppercase tracking-wide">
            {line.slice(4)}
          </h3>
        );
      } else if (line.match(/^\s*- /)) {
        const indent = line.startsWith('  ');
        elements.push(
          <div key={key++} className={`flex gap-1.5 ${indent ? 'ml-4' : ''}`}>
            <span className="text-cyan-500 mt-0.5 shrink-0">•</span>
            <span className="text-slate-300 text-xs">{renderInline(line.replace(/^\s*- /, ''))}</span>
          </div>
        );
      } else if (line.startsWith('*') && line.endsWith('*') && line.length > 2) {
        elements.push(
          <p key={key++} className="text-[10px] text-slate-500 italic mt-2">{line.slice(1, -1)}</p>
        );
      } else if (line.trim() === '') {
        elements.push(<div key={key++} className="h-1" />);
      } else {
        elements.push(
          <p key={key++} className="text-xs text-slate-300">{renderInline(line)}</p>
        );
      }
    }
    return elements;
  };

  return (
    <div className="space-y-5 max-w-5xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <Bot className="w-5 h-5 text-cyan-400" />
            <span>AI Investigation Assistant (Graph-RAG)</span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Strictly grounded in graph traversals and verifiable evidence records. Answers differ per entity based on real seeded data.
          </p>
        </div>

        {/* Target Entity Context Pickers */}
        <div className="flex items-center gap-2 text-xs">
          <div className="flex items-center gap-1.5 bg-slate-900 border border-slate-700 px-2.5 py-1.5 rounded-lg">
            <span className="text-slate-400 font-mono">Entity:</span>
            <input
              type="text"
              value={entityId}
              onChange={(e) => setEntityId(e.target.value)}
              placeholder="P014"
              className="bg-transparent border-none text-cyan-300 font-mono w-16 uppercase focus:outline-none"
            />
          </div>
          <div className="flex items-center gap-1.5 bg-slate-900 border border-slate-700 px-2.5 py-1.5 rounded-lg">
            <span className="text-slate-400 font-mono">Case:</span>
            <input
              type="text"
              value={caseId}
              onChange={(e) => setCaseId(e.target.value)}
              placeholder="CASE-2026-001"
              className="bg-transparent border-none text-slate-200 font-mono w-28 uppercase focus:outline-none"
            />
          </div>
        </div>
      </div>

      {/* Entity context badge */}
      <div className="flex items-center gap-2 text-[10px] font-mono">
        <span className="px-2 py-0.5 rounded-full bg-cyan-950/60 border border-cyan-700/40 text-cyan-300">
          Context: {entityId || 'None'} / {caseId || 'None'}
        </span>
        <span className="text-slate-500">responses grounded in this entity's real graph data</span>
      </div>

      {/* Chat Messages Container */}
      <div className="p-4 sm:p-6 rounded-2xl border border-slate-800 bg-slate-900/60 backdrop-blur-md shadow-2xl space-y-4 min-h-[480px] max-h-[600px] overflow-y-auto">
        {messages.map((msg, idx) => (
          <div key={idx} className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
            <div
              className={`p-4 rounded-2xl max-w-3xl space-y-0.5 leading-relaxed shadow-lg ${
                msg.role === 'user'
                  ? 'bg-blue-600 text-white text-xs rounded-br-none'
                  : 'bg-slate-950/90 border border-slate-800 text-slate-200 rounded-bl-none'
              }`}
            >
              {msg.role === 'assistant' ? (
                <div className="space-y-0.5">{renderMarkdown(msg.content)}</div>
              ) : (
                <div className="whitespace-pre-line text-xs">{msg.content}</div>
              )}

              {/* Citations Footer */}
              {msg.citations && msg.citations.length > 0 && (
                <div className="pt-2 border-t border-slate-800/80 flex flex-wrap items-center gap-1.5 text-[10px] font-mono text-slate-400 mt-2">
                  <span className="text-cyan-400 font-semibold flex items-center gap-1">
                    <FileCheck className="w-3 h-3 text-cyan-400" />
                    Verified Evidence Citations:
                  </span>
                  {msg.citations.map((c) => (
                    <button
                      key={c}
                      onClick={() => setSelectedEvidenceId && setSelectedEvidenceId(c)}
                      className="px-2 py-0.5 rounded bg-slate-800 hover:bg-cyan-950/80 text-slate-300 hover:text-cyan-300 border border-slate-700 hover:border-cyan-500/50 flex items-center gap-1 transition-all cursor-pointer shadow-sm group"
                      title={`Inspect provenance dossier for ${c}`}
                    >
                      <span>{c}</span>
                      <ExternalLink className="w-2.5 h-2.5 text-slate-500 group-hover:text-cyan-400" />
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex items-center gap-2 text-xs text-cyan-400 font-mono p-3 bg-slate-950/60 rounded-xl border border-slate-800 w-fit">
            <div className="w-4 h-4 border-2 border-cyan-400 border-t-transparent rounded-full animate-spin"></div>
            <span>Traversing Knowledge Graph & Synthesizing Grounded Brief...</span>
          </div>
        )}
      </div>

      {/* Quick Prompts */}
      <div className="space-y-1.5">
        <div className="text-[10px] font-mono text-slate-400 uppercase tracking-wider flex items-center gap-1">
          <Sparkles className="w-3 h-3 text-cyan-400" />
          <span>Recommended Investigation Prompts:</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {quickQuestions.map((q) => (
            <button
              key={q}
              onClick={() => handleSend(q)}
              className="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 hover:border-cyan-500/40 text-slate-300 text-xs transition-colors"
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {/* Input Box */}
      <form
        onSubmit={(e) => { e.preventDefault(); handleSend(); }}
        className="relative"
      >
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={`Ask about target ${entityId || 'entity'} or network structure...`}
          className="w-full pl-4 pr-12 py-3 rounded-xl bg-slate-900 border border-slate-700 text-xs text-slate-100 placeholder-slate-400 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 font-sans shadow-lg"
        />
        <button
          type="submit"
          disabled={loading || !question.trim()}
          className="absolute right-2.5 top-2 p-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white disabled:opacity-50 transition-colors shadow-md"
        >
          <Send className="w-3.5 h-3.5" />
        </button>
      </form>
    </div>
  );
};
