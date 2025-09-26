from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

# Import weather tools
from weather_app.tools.custom_tool import get_weather_data, parse_weather_data
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

@CrewBase
class WeatherApp():
    """WeatherApp crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools
    @agent
    def weather_data_collector(self) -> Agent:
        return Agent(
            config=self.agents_config['weather_data_collector'], # type: ignore[index]
            verbose=True,
            tools=[get_weather_data, parse_weather_data]
        )

    @agent
    def weather_report_generator(self) -> Agent:
        return Agent(
            config=self.agents_config['weather_report_generator'], # type: ignore[index]
            verbose=True
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def weather_data_collection_task(self) -> Task:
        return Task(
            config=self.tasks_config['weather_data_collection_task'], # type: ignore[index]
        )

    @task
    def weather_report_generation_task(self) -> Task:
        return Task(
            config=self.tasks_config['weather_report_generation_task'], # type: ignore[index]
            output_file='weather_report.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the WeatherApp crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
