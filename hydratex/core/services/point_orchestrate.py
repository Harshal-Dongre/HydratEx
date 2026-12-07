
from hydratex.config.input_parameter import InputParameter
from hydratex.config.system_conditions import SystemConditions
from hydratex.config.system_config import SimulationFlags, SystemConfig
from hydratex.core.exceptions import (
    ConvergenceError,
    UnsupportedModelError,
    UnsupportedRangeError,
)
from hydratex.core.methods.search_methods import set_search_method
from hydratex.core.run_simulation import EquilibriumSolver
from hydratex.core.services.result_postprocess import (
    SimulationMetadata,
    process_simulation_results,
)
from hydratex.data.create_guest_bundle import GuestBundle, GuestBundleData
from hydratex.data.input_validation import validate_input_params
from hydratex.utils.execution_timer import measure_execution_time
from hydratex.utils.export_csv import export_formatted_csv
from hydratex.utils.logging_utils import LoggerManager
from hydratex.utils.summary_encode_utils import summary_context_generator


class Orchestrate:
    def __init__(
        self,
        input_params: InputParameter,
        sim_flags: SimulationFlags,
    ):
        self.input_params = input_params
        self.sim_flags = sim_flags

        self.sys_config: SystemConfig
        self.guest_bundle_dict: dict[str, GuestBundle]
        self.sys_condition: SystemConditions
        self.method = None
        self.logger = None


    def _validate_inputs(self):
        self.sys_config = validate_input_params(self.input_params)

    def _set_search_method(self):
        self.search_method = set_search_method(self.input_params)

    def _build_guest_bundle(self):
        bundle = GuestBundleData(
            sys_config=self.sys_config, search_method=self.search_method
        )
        guest_bundle = bundle.populate()

        key = guest_bundle.compound_id.code
        self.guest_bundle_dict = {key: guest_bundle}

    def _logger_options(self):

        # list of components
        if not self.sys_config.is_pure_system:
            raise NotImplementedError(
                "Multiple guests are currently not implemented within Hydratex. Stay tuned."
            )

        guest_list = self.sys_config.primary_guest.code

        # Initialize globally based on config flags
        LoggerManager.initialize(
            guest_label=guest_list,
            job_type="sgl",
            temp_bounds=self.input_params.temperature,
            verbose=self.sim_flags.verbose,
            save_files=self.sim_flags.save_files,
        )

        # standard phase logger and context
        self.logger = LoggerManager.get_phase_logger("START")
        self.logger.info("Initiating simulation metadata")
        logger_metadata = LoggerManager.get_run_metadata()

        return logger_metadata

    def _set_sys_condition(self):

        # single point simulation - so no need of upper and lower bounds
        self.sys_condition = SystemConditions(
            temperature=self.input_params.temperature,
            pressure=self.input_params.pressure,
        )

    def _simulation_metadata(self):

        simulation_metadata: SimulationMetadata = SimulationMetadata()

        simulation_metadata.logger = self._logger_options()

        simulation_metadata.summary = summary_context_generator(
            sys_config=self.sys_config,
            sys_condition=[self.sys_condition],
            logger_context=simulation_metadata.logger,
        )

        self.logger.info(
            f"Starting HydratEx simulation... at {self.sys_condition.temperature} Kelvin", extra={"phase": "SIMULATION"}
        )
        self.logger.info(
            "Pressure search algorithm initiated...", extra={"phase": "SIMULATION"}
        )

        return simulation_metadata

    def _process_sim_results(
            self,
            phase_equilib_state,
            simulation_metadata,
    ):

        processed_result, processed_result_df = process_simulation_results(
            equilib_results=phase_equilib_state,
            simulation_metadata=simulation_metadata
        )

        if self.sim_flags.save_files:
            export_formatted_csv(
                df=processed_result_df,
                file_id=simulation_metadata.logger.file_stem
            )

        return processed_result, processed_result_df


class SinglePoint(Orchestrate):

    @measure_execution_time
    def orchestrate(self):

        self._validate_inputs()

        self._set_sys_condition()

        self._set_search_method()

        simulation_metadata = self._simulation_metadata()

        self._build_guest_bundle()

        # Run Simulation
        equilibrium_state = EquilibriumSolver(
            sys_config=self.sys_config,
            sys_condition=self.sys_condition,
            guest_bundle_dict=self.guest_bundle_dict,
            search_method=self.search_method,
        )

        phase_equilib_state = equilibrium_state.solve()

        return phase_equilib_state, simulation_metadata


    def run(self):

        phase_equilib_state, simulation_metadata = self.orchestrate()
        simulation_metadata.execution_time = type(self).orchestrate.last_execution_time

        if phase_equilib_state.convergence_metadata.success:
            processed_result, processed_result_df = self._process_sim_results(
                phase_equilib_state=phase_equilib_state,
                simulation_metadata = simulation_metadata,
            )
            return processed_result, processed_result_df

        else:
            raise ConvergenceError(
                f"The system for {self.sys_config.primary_guest.code.upper()} did not converge at {self.sys_condition.temperature} Kelvin."
            )
