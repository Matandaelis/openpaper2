"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Download, FileText, Loader2 } from "lucide-react";
import { fetchFromApi } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
} from "@/components/ui/select";

type DraftJob = {
    id: string;
    topic: string;
    academic_level: string;
    language: string;
    citation_style: string;
    status: string;
    status_message: string | null;
    error_message: string | null;
    pdf_url: string | null;
    docx_url: string | null;
    created_at: string | null;
};

export default function ProjectDraftsPage() {
    const params = useParams();
    const projectId = params.projectId as string;
    const [topic, setTopic] = useState("");
    const [academicLevel, setAcademicLevel] = useState("master");
    const [language, setLanguage] = useState("en");
    const [citationStyle, setCitationStyle] = useState("apa");
    const [jobs, setJobs] = useState<DraftJob[]>([]);
    const [isCreating, setIsCreating] = useState(false);
    const [error, setError] = useState("");

    const loadJobs = async () => {
        try {
            const response = await fetchFromApi(`/api/projects/drafts/jobs/${projectId}`);
            setJobs(response.jobs);
        } catch (loadError) {
            setError(loadError instanceof Error ? loadError.message : "Failed to load drafts");
        }
    };

    useEffect(() => {
        void loadJobs();
    }, [projectId]);

    useEffect(() => {
        if (!jobs.some((job) => job.status === "pending" || job.status === "running")) {
            return;
        }
        const timer = window.setInterval(loadJobs, 3000);
        return () => window.clearInterval(timer);
    }, [jobs, projectId]);

    const createDraft = async () => {
        if (topic.trim().length < 3) return;
        setIsCreating(true);
        setError("");
        try {
            await fetchFromApi("/api/projects/drafts", {
                method: "POST",
                body: JSON.stringify({
                    project_id: projectId,
                    topic: topic.trim(),
                    academic_level: academicLevel,
                    language: language,
                    citation_style: citationStyle,
                    output_type: "full",
                }),
            });
            setTopic("");
            await loadJobs();
        } catch (createError) {
            setError(createError instanceof Error ? createError.message : "Failed to start draft");
        } finally {
            setIsCreating(false);
        }
    };

    return (
        <div className="flex-1 overflow-y-auto p-6">
            <div className="mx-auto max-w-4xl space-y-6">
                <div>
                    <h1 className="text-2xl font-semibold">Research drafts</h1>
                    <p className="mt-1 text-sm text-muted-foreground">
                        Generate a cited research paper or thesis from this project&apos;s library.
                    </p>
                </div>

                <div className="rounded-lg border p-4 space-y-4">
                    <Textarea
                        value={topic}
                        onChange={(event) => setTopic(event.target.value)}
                        placeholder="Describe the research topic..."
                        className="min-h-24"
                    />
                    <div className="grid gap-3 sm:grid-cols-3">
                        <Select value={academicLevel} onValueChange={setAcademicLevel}>
                            <SelectTrigger><SelectValue placeholder="Academic level" /></SelectTrigger>
                            <SelectContent>
                                <SelectItem value="bachelor">Bachelor</SelectItem>
                                <SelectItem value="master">Master</SelectItem>
                                <SelectItem value="phd">PhD</SelectItem>
                            </SelectContent>
                        </Select>
                        <Input
                            value={language}
                            onChange={(event) => setLanguage(event.target.value)}
                            placeholder="Language (en)"
                        />
                        <Select value={citationStyle} onValueChange={setCitationStyle}>
                            <SelectTrigger><SelectValue placeholder="Citation style" /></SelectTrigger>
                            <SelectContent>
                                <SelectItem value="apa">APA</SelectItem>
                                <SelectItem value="ieee">IEEE</SelectItem>
                            </SelectContent>
                        </Select>
                    </div>
                    {error && <p className="text-sm text-red-500">{error}</p>}
                    <Button onClick={createDraft} disabled={isCreating || topic.trim().length < 3}>
                        {isCreating ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <FileText className="mr-2 h-4 w-4" />}
                        Generate draft
                    </Button>
                </div>

                <div className="space-y-3">
                    {jobs.map((job) => (
                        <div key={job.id} className="rounded-lg border p-4">
                            <div className="flex items-start justify-between gap-4">
                                <div className="min-w-0">
                                    <p className="font-medium">{job.topic}</p>
                                    <p className="mt-1 text-sm text-muted-foreground">
                                        {job.status_message || job.status} · {job.academic_level} · {job.citation_style.toUpperCase()}
                                    </p>
                                    {job.error_message && (
                                        <p className="mt-2 text-sm text-red-500">{job.error_message}</p>
                                    )}
                                </div>
                                {(job.status === "pending" || job.status === "running") && (
                                    <Loader2 className="h-5 w-5 animate-spin text-muted-foreground" />
                                )}
                            </div>
                            {job.status === "completed" && (
                                <div className="mt-4 flex gap-2">
                                    {job.pdf_url && (
                                        <Button asChild variant="outline" size="sm">
                                            <a href={job.pdf_url} target="_blank" rel="noreferrer">
                                                <Download className="mr-2 h-4 w-4" /> PDF
                                            </a>
                                        </Button>
                                    )}
                                    {job.docx_url && (
                                        <Button asChild variant="outline" size="sm">
                                            <a href={job.docx_url} target="_blank" rel="noreferrer">
                                                <Download className="mr-2 h-4 w-4" /> DOCX
                                            </a>
                                        </Button>
                                    )}
                                </div>
                            )}
                        </div>
                    ))}
                    {jobs.length === 0 && (
                        <p className="rounded-lg border border-dashed p-8 text-center text-sm text-muted-foreground">
                            No drafts generated yet.
                        </p>
                    )}
                </div>
            </div>
        </div>
    );
}
