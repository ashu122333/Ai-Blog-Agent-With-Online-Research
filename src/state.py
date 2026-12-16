from typing import TypedDict,List,Annotated,Optional,Literal
from pydantic import BaseModel,Field
import operator


class Task(BaseModel):
    id: int
    title: str

    goal: str = Field(
        ...,
        description="One sentence describing what the reader should be able to do/understand after this section.",
    )
    bullets: List[str] = Field(
        ...,
        min_length=3,
        max_length=6,
        description="3–6 concrete, non-overlapping subpoints to cover in this section.",
    )
    target_words: int = Field(..., description="Target word count for this section (120–550).")

    tags: List[str] = Field(default_factory=list)
    requires_research: bool = False
    requires_citations: bool = False
    requires_code: bool = False

class Plan(BaseModel):
    blog_title: str
    audience: str
    tone: str
    blog_kind: Literal["explainer", "tutorial", "news_roundup", "comparison", "system_design"] = "explainer"
    constraints: List[str] = Field(default_factory=list)
    tasks: List[Task]


class EvidenceItem(BaseModel):
    title:str
    url:str
    published_at:Optional[str]=None
    snippet:Optional[str]=None
    source:Optional[str]=None

class EvidencePackage(BaseModel):
    evidence:List[EvidenceItem]=Field(default_factory=list)    

class RouterDecision(BaseModel):
    needs_research:bool
    mode:Literal["closed_book","open_book","hybrid"]
    queries:List[str]=Field(default_factory=list,description="A list of queries to be sent to the research agent. Only include queries if needs_research is True.")

class State(TypedDict):
    topic:str

    mode:str
    needs_research:bool=False
    evidence:List[EvidenceItem]
    queries: List[str]
    plan:Plan

    # reducer result from workers will get concatinated automatically 
    sections: Annotated[List[tuple[int,str]],operator.add]      # (task_id , section_md)
    final:str    