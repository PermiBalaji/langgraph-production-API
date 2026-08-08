
from typing import Optional,TypedDict
from langgraph.graph import StateGraph,START,END
from langgraph.graph.message import Annotated,add_messages
from langchain_core.messages import BaseMessage,AIMessage,HumanMessage
from langchain_groq import ChatGroq
from langsmith import traceable
from app.config import get_settings
class AgentState(TypedDict):
    """State for the langgraph workflow"""
    messages:Annotated[list[BaseMessage],add_messages]
    error:Optional[str]
    model_used:str
    retry_count:int

# === Agent Builder ===

class ProductionAgent:
    """
    Production LangGraph agent with:
    - Retry on failure (model fallback)
    - Graceful error handling
    - LangSmith tracing
    """
    def __init__(self):
        settings=get_settings()
        self.primary_llm=ChatGroq(
            model=settings.primary_model,
            temperature=0,
            max_retries=0,
            timeout=30,
            api_key=settings.groq_api_key
        )
        self.fallback_llm=ChatGroq(
            model=settings.fallback_model,
            temperature=0,
            max_retries=0,
            timeout=30,
            api_key=settings.groq_api_key
        )
        self.max_retries=settings.max_retries
        self.graph=self._build_graph()

    def _build_graph(self):
        """Building the langgraph workflow for the nodes"""
        def process_message(state:AgentState)->dict:
            """Try to process the message with the primary model"""
            try:
                response=self.primary_llm.invoke(state['messages'])
                return {
                    "messages":[response],
                    "error":None,
                    "model_used":"primary_model"
                }
            except Exception as e:
                return {
                    "error":str(e),
                    "retry_count":state.get("retry_count",0)+1,
                    "model_used":""
                }
        def try_fallback(state:AgentState)->dict:
            """If primary model fails retry with the fallback model"""
            try:
                response=self.fallback_llm.invoke(state["messages"])
                return {
                    "messages":[response],
                    "error":None,
                    "model_used":"fallback_model"
                }
            except Exception as e:
                return {
                    "error":str(e),
                    "model_used":""
                }
        def handle_error(state:AgentState)->dict:
            """Respond with a graceful message"""
            return {
                "messages": [
                    AIMessage(content=(
                        "I'm sorry, I'm having trouble processing your request "
                        "right now. Please try again in a moment."
                    ))
                ],
                "model_used":"error_handler"
            }
        def route_after_process(state:AgentState)->str:
            if state.get("error") is None:
                return "done"
            elif state.get("retry_count")<self.max_retries:
                return "fallback"
            else:
                return "error"
        def route_after_fallback(state:AgentState)->str:
            if state.get("error") is None:
                return "done"
            else:
                return "error"
        #build the graph
        graph=StateGraph(AgentState)

        graph.add_node("process",process_message)
        graph.add_node("fallback",try_fallback)
        graph.add_node("error",handle_error)

        graph.add_edge(START,"process")
        graph.add_conditional_edges("process",route_after_process,{"done":END,"fallback":"fallback","error":"error"})
        graph.add_conditional_edges("fallback",route_after_fallback,{"done":END,"error":"error"})

        return graph.compile()

    @traceable(name="production_agent_invoke")
    def invoke(self,message:str)->dict:
        """
        Invoke the agent with a user message.
        Returns: {"response": str, "model_used": str, "error": str | None}
        """
        result=self.graph.invoke({
            "messages":[HumanMessage(content=message)],
            "error":None,
            "model_used":"",
            "retry_count":0
        })
        return {
            "response":result["messages"][-1].content,
            "model_used": result.get("model_used", "unknown"),
            "error": result.get("error")
        }
        