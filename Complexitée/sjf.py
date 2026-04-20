import bisect
import heapq

import pandas as pd
import streamlit as st


def render_styled_table(dataframe, gradients, header_color="#1f6feb"):
    # O(1): Start from the base Styler object for the DataFrame.
    styler = dataframe.style

    # O(k): Apply one gradient per requested column (k = number of styled columns).
    for column_name, cmap_name in gradients:
        # O(1): Check that the column exists before styling to avoid runtime errors.
        if column_name in dataframe.columns:
            # O(n): Color values in one column across all rows.
            styler = styler.background_gradient(subset=[column_name], cmap=cmap_name)

    # O(1): Center all cell content for a cleaner, professional layout.
    styler = styler.set_properties(**{"text-align": "center"})

    # O(1): Apply a consistent visual style to the table headers.
    styler = styler.set_table_styles(
        [
            {
                "selector": "th",
                "props": [
                    ("background-color", header_color),
                    ("color", "white"),
                    ("font-weight", "600"),
                ],
            }
        ]
    )

    # O(1): Render the styled table in Streamlit.
    st.table(styler)


def solve_sjf(tasks):
    # O(n log n): Sort tasks by shortest processing time (SJF rule).
    ordered_tasks = sorted(tasks, key=lambda task: (task["duration"], task["id"]))

    # O(1): Track the current time on the single machine.
    current_time = 0
    # O(1): Prepare output rows for visualization.
    schedule = []

    # O(n): Visit each task once after sorting.
    for task in ordered_tasks:
        # O(1): Start time is the current machine time.
        start_time = current_time
        # O(1): End time equals start plus duration.
        end_time = start_time + task["duration"]
        # O(1): Waiting time equals start time when all jobs are available at t=0.
        waiting_time = start_time
        # O(1): Turnaround time equals completion time in this simplified setting.
        turnaround_time = end_time

        # O(1): Add one fully computed row for the output table.
        schedule.append(
            {
                "Tache": task["id"],
                "Duree": task["duration"],
                "Debut": start_time,
                "Fin": end_time,
                "Attente": waiting_time,
                "Rotation": turnaround_time,
            }
        )

        # O(1): Move the machine clock to the end of the executed task.
        current_time = end_time

    # O(n): Sum waiting times to compute average waiting time.
    total_wait = sum(row["Attente"] for row in schedule)
    # O(1): Protect against division by zero when there are no rows.
    avg_wait = (total_wait / len(schedule)) if schedule else 0.0

    # O(1): Total time is the final completion time.
    total_time = current_time

    # O(1): Return schedule rows and aggregate metrics for the UI.
    return schedule, {"attente_moyenne": avg_wait, "temps_total": total_time}


def solve_lpt(tasks, machine_count):
    # O(n log n): Sort tasks by longest duration first (LPT heuristic).
    ordered_tasks = sorted(tasks, key=lambda task: task["duration"], reverse=True)

    # O(m): Create a heap with (load, machine_id) for each machine.
    machine_heap = [(0, machine_id) for machine_id in range(1, machine_count + 1)]
    # O(m): Transform list into a valid min-heap.
    heapq.heapify(machine_heap)

    # O(m): Keep explicit final load per machine for reporting.
    machine_loads = {machine_id: 0 for machine_id in range(1, machine_count + 1)}
    # O(1): Store assignment rows for the output table.
    assignments = []

    # O(n log m): For each task, pop and push one machine in the heap.
    for task in ordered_tasks:
        # O(log m): Get currently least loaded machine.
        current_load, machine_id = heapq.heappop(machine_heap)
        # O(1): Start task when that machine becomes available.
        start_time = current_load
        # O(1): End time equals start plus task duration.
        end_time = start_time + task["duration"]

        # O(1): Add one assignment row.
        assignments.append(
            {
                "Tache": task["id"],
                "Duree": task["duration"],
                "Machine": machine_id,
                "Debut": start_time,
                "Fin": end_time,
            }
        )

        # O(1): Update machine load dictionary.
        machine_loads[machine_id] = end_time
        # O(log m): Push machine back with its new load.
        heapq.heappush(machine_heap, (end_time, machine_id))

    # O(m log m): Sort machine loads for consistent display order.
    load_rows = [
        {"Machine": machine_id, "Charge": load}
        for machine_id, load in sorted(machine_loads.items(), key=lambda item: item[0])
    ]

    # O(m): Compute makespan as maximum machine load.
    makespan = max(machine_loads.values()) if machine_loads else 0
    # O(m): Compute average load for dashboard metric.
    average_load = (sum(machine_loads.values()) / machine_count) if machine_count else 0.0

    # O(1): Return assignment table, machine load table, and metrics.
    return assignments, load_rows, {
        "makespan": makespan,
        "charge_moyenne": average_load,
        "nb_taches": len(tasks),
    }


def solve_edf(tasks):
    # O(n log n): Sort jobs by earliest deadline first.
    ordered_tasks = sorted(tasks, key=lambda task: (task["deadline"], task["id"]))

    # O(1): Track current execution time on one machine.
    current_time = 0
    # O(1): Collect rows for output table.
    schedule = []

    # O(n): Schedule each task exactly once.
    for task in ordered_tasks:
        # O(1): Task starts when machine is free.
        start_time = current_time
        # O(1): Completion time from duration.
        end_time = start_time + task["duration"]
        # O(1): Lateness can be negative if early.
        lateness = end_time - task["deadline"]
        # O(1): Tardiness is lateness clamped at zero.
        tardiness = max(0, lateness)

        # O(1): Add detailed row to result table.
        schedule.append(
            {
                "Tache": task["id"],
                "Duree": task["duration"],
                "Deadline": task["deadline"],
                "Debut": start_time,
                "Fin": end_time,
                "Retard_Echeance": lateness,
                "Retard": tardiness,
            }
        )

        # O(1): Move timeline forward.
        current_time = end_time

    # O(n): Aggregate tardiness.
    total_tardiness = sum(row["Retard"] for row in schedule)
    # O(1): Average tardiness over all tasks.
    avg_tardiness = (total_tardiness / len(schedule)) if schedule else 0.0
    # O(n): Compute maximum lateness across rows.
    max_lateness = max((row["Retard_Echeance"] for row in schedule), default=0)
    # O(n): Count delayed tasks.
    delayed_tasks = sum(1 for row in schedule if row["Retard"] > 0)

    # O(1): Return schedule and summary metrics.
    return schedule, {
        "retard_moyen": avg_tardiness,
        "retard_max": max_lateness,
        "taches_retard": delayed_tasks,
        "temps_total": current_time,
    }


def build_johnson_sequence(tasks):
    # O(n): Copy input list so the original order remains unchanged.
    remaining_tasks = tasks.copy()
    # O(1): Front list stores jobs selected for the beginning.
    front = []
    # O(1): Back list stores jobs selected for the end.
    back = []

    # O(n^2): Each iteration scans remaining jobs and removes one.
    while remaining_tasks:
        # O(k): Pick job with global minimum processing time on either machine.
        selected_task = min(remaining_tasks, key=lambda task: min(task["m1"], task["m2"]))

        # O(1): If min time is on M1, place at the front; else place at the back.
        if selected_task["m1"] <= selected_task["m2"]:
            # O(1): Append to front sequence.
            front.append(selected_task)
        else:
            # O(1): Append to back list (reversed once at the end).
            back.append(selected_task)

        # O(k): Remove selected job from remaining set.
        remaining_tasks.remove(selected_task)

    # O(n): Final Johnson order is front + reversed(back).
    return front + list(reversed(back))


def solve_johnson(tasks):
    # O(n^2): Build Johnson sequence for 2-machine flow-shop.
    sequence = build_johnson_sequence(tasks)

    # O(1): Clocks for machine 1 and machine 2.
    time_m1 = 0
    # O(1): Clock for machine 2 completion.
    time_m2 = 0
    # O(1): Aggregate idle time on machine 2.
    idle_m2 = 0
    # O(1): Output rows with detailed timing.
    rows = []

    # O(n): Simulate processing in sequence order.
    for position, task in enumerate(sequence, start=1):
        # O(1): Start and end times on machine 1.
        start_m1 = time_m1
        # O(1): Completion on machine 1.
        end_m1 = start_m1 + task["m1"]

        # O(1): Machine 2 can start after both M2 availability and M1 completion.
        start_m2 = max(time_m2, end_m1)
        # O(1): Idle time is gap between previous M2 end and new M2 start.
        idle_m2 += max(0, start_m2 - time_m2)
        # O(1): Completion time on machine 2.
        end_m2 = start_m2 + task["m2"]

        # O(1): Store one detailed row.
        rows.append(
            {
                "Ordre": position,
                "Tache": task["id"],
                "Duree_M1": task["m1"],
                "Duree_M2": task["m2"],
                "Debut_M1": start_m1,
                "Fin_M1": end_m1,
                "Debut_M2": start_m2,
                "Fin_M2": end_m2,
            }
        )

        # O(1): Advance both machine clocks.
        time_m1 = end_m1
        # O(1): Advance machine 2 clock.
        time_m2 = end_m2

    # O(1): Makespan is completion time of the last job on machine 2.
    makespan = time_m2
    # O(n): Average flow time on machine 2 (mean completion).
    flow_mean = (sum(row["Fin_M2"] for row in rows) / len(rows)) if rows else 0.0

    # O(1): Return table rows and summary metrics.
    return rows, {
        "makespan": makespan,
        "inactivite_m2": idle_m2,
        "flux_moyen": flow_mean,
    }


def solve_weighted_job_scheduling(jobs):
    # O(n log n): Sort jobs by finish time for weighted interval DP.
    ordered_jobs = sorted(jobs, key=lambda job: (job["end"], job["start"], job["id"]))

    # O(n): Extract finish times for binary-search compatibility queries.
    end_times = [job["end"] for job in ordered_jobs]
    # O(1): Prepare compatibility index array p(i).
    compatible_indices = []

    # O(n log n): Compute predecessor index with binary search for each job.
    for index, job in enumerate(ordered_jobs):
        # O(log n): Find rightmost job ending before current job starts.
        compatible_index = bisect.bisect_right(end_times, job["start"], hi=index) - 1
        # O(1): Save predecessor index.
        compatible_indices.append(compatible_index)

    # O(1): Number of sorted jobs.
    n = len(ordered_jobs)
    # O(n): DP table where dp[i] is optimal profit using first i jobs.
    dp = [0] * (n + 1)
    # O(n): Track whether job i is taken in the optimal decision at state i.
    take = [False] * (n + 1)
    # O(n): Parent pointers to reconstruct selected jobs.
    parent = [0] * (n + 1)

    # O(n): Fill DP table once from left to right.
    for i in range(1, n + 1):
        # O(1): Profit if we include current job i-1.
        include_profit = ordered_jobs[i - 1]["profit"] + dp[compatible_indices[i - 1] + 1]
        # O(1): Profit if we exclude current job.
        exclude_profit = dp[i - 1]

        # O(1): Keep the better of include/exclude decisions.
        if include_profit > exclude_profit:
            # O(1): Save best value when including the job.
            dp[i] = include_profit
            # O(1): Mark decision for reconstruction.
            take[i] = True
            # O(1): Jump to compatible predecessor when reconstructing.
            parent[i] = compatible_indices[i - 1] + 1
        else:
            # O(1): Save best value when excluding the job.
            dp[i] = exclude_profit
            # O(1): Mark exclusion decision.
            take[i] = False
            # O(1): Parent becomes previous DP state.
            parent[i] = i - 1

    # O(1): Prepare selected jobs list.
    selected_jobs = []
    # O(1): Start reconstruction at full DP state.
    cursor = n

    # O(n): Reconstruct selected set by following decisions backwards.
    while cursor > 0:
        # O(1): If job is selected at this state, keep it.
        if take[cursor]:
            # O(1): Add current job.
            selected_jobs.append(ordered_jobs[cursor - 1])
            # O(1): Jump to compatible predecessor state.
            cursor = parent[cursor]
        else:
            # O(1): Move to previous state when job is excluded.
            cursor -= 1

    # O(n): Restore chronological order after backward reconstruction.
    selected_jobs.reverse()

    # O(n): Build analysis rows to explain compatibility and DP values.
    analysis_rows = []
    for index, job in enumerate(ordered_jobs, start=1):
        # O(1): Fetch predecessor index for this job.
        compatible_index = compatible_indices[index - 1]
        # O(1): Read predecessor job ID when one exists.
        compatible_job = ordered_jobs[compatible_index]["id"] if compatible_index >= 0 else "-"
        # O(1): Add one row describing the DP state.
        analysis_rows.append(
            {
                "Job": job["id"],
                "Debut": job["start"],
                "Fin": job["end"],
                "Profit": job["profit"],
                "Compatible": compatible_job,
                "DP_Optimal": dp[index],
            }
        )

    # O(n): Convert selected jobs into a display table.
    selected_rows = [
        {
            "Job": job["id"],
            "Debut": job["start"],
            "Fin": job["end"],
            "Profit": job["profit"],
        }
        for job in selected_jobs
    ]

    # O(n): Compute scheduling horizon from selected jobs.
    horizon = max((job["end"] for job in selected_jobs), default=0)

    # O(1): Return selected rows, analysis rows, and key metrics.
    return selected_rows, analysis_rows, {
        "profit_max": dp[n],
        "jobs_selectionnes": len(selected_rows),
        "horizon": horizon,
    }


def render_sjf_panel():
    # O(1): Section title for SJF module.
    st.subheader("SJF - Shortest Job First")
    # O(1): User guidance caption.
    st.caption("Tri des taches par duree croissante sur une machine unique.")

    # O(1): Default values improve UX for first execution.
    default_durations = [5, 2, 8, 3, 6]

    # O(1): Start dedicated form for SJF inputs.
    with st.form("form_sjf"):
        # O(1): Number of tasks to create dynamic rows.
        task_count = int(st.number_input("Nombre de taches", min_value=1, max_value=20, value=5, step=1))
        # O(1): Input accumulator.
        tasks = []

        # O(n): Build one input row per task.
        for index in range(task_count):
            # O(1): Two-column layout for clear data entry.
            col_id, col_duration = st.columns([2, 1])
            with col_id:
                # O(1): Task identifier input.
                task_id = st.text_input(
                    f"ID tache {index + 1}",
                    value=f"T{index + 1}",
                    key=f"sjf_id_{index}",
                )
            with col_duration:
                # O(1): Default duration fallback.
                default_duration = default_durations[index] if index < len(default_durations) else 1
                # O(1): Duration input.
                duration = st.number_input(
                    f"Duree {index + 1}",
                    min_value=1,
                    value=int(default_duration),
                    step=1,
                    key=f"sjf_duration_{index}",
                )

            # O(1): Save one normalized task.
            tasks.append({"id": task_id.strip() or f"T{index + 1}", "duration": int(duration)})

        # O(1): Submit button triggers computation.
        submitted = st.form_submit_button("Calculer SJF")

    # O(1): Run solver only after submit.
    if submitted:
        # O(n log n): Execute SJF solver.
        schedule, metrics = solve_sjf(tasks)
        # O(n): Convert rows to DataFrame for rendering.
        schedule_df = pd.DataFrame(schedule)

        # O(1): Display styled SJF table.
        render_styled_table(
            schedule_df,
            [("Duree", "YlOrBr"), ("Attente", "Blues"), ("Rotation", "Greens")],
            header_color="#1f6feb",
        )

        # O(1): Render KPI cards.
        col_a, col_b = st.columns(2)
        # O(1): Average wait metric.
        col_a.metric("Attente moyenne", f"{metrics['attente_moyenne']:.2f}")
        # O(1): Total makespan metric.
        col_b.metric("Temps total", int(metrics["temps_total"]))


def render_lpt_panel():
    # O(1): Section title for LPT module.
    st.subheader("LPT - Longest Processing Time (multi-machines)")
    # O(1): Explain the heuristic objective.
    st.caption("Affectation gloutonne sur la machine la moins chargee pour reduire le makespan.")

    # O(1): Default values for quick demo.
    default_durations = [9, 7, 6, 5, 4, 3]

    # O(1): Start dedicated form for LPT inputs.
    with st.form("form_lpt"):
        # O(1): Number of tasks.
        task_count = int(st.number_input("Nombre de taches", min_value=1, max_value=30, value=6, step=1))
        # O(1): Number of identical machines.
        machine_count = int(st.number_input("Nombre de machines", min_value=2, max_value=10, value=3, step=1))
        # O(1): Input accumulator.
        tasks = []

        # O(n): Create one row of inputs per task.
        for index in range(task_count):
            # O(1): Two-column layout for clean input.
            col_id, col_duration = st.columns([2, 1])
            with col_id:
                # O(1): Task label input.
                task_id = st.text_input(
                    f"ID tache {index + 1}",
                    value=f"J{index + 1}",
                    key=f"lpt_id_{index}",
                )
            with col_duration:
                # O(1): Suggested default duration.
                default_duration = default_durations[index] if index < len(default_durations) else 2
                # O(1): Task duration input.
                duration = st.number_input(
                    f"Duree {index + 1}",
                    min_value=1,
                    value=int(default_duration),
                    step=1,
                    key=f"lpt_duration_{index}",
                )

            # O(1): Store normalized task object.
            tasks.append({"id": task_id.strip() or f"J{index + 1}", "duration": int(duration)})

        # O(1): Submit button for LPT run.
        submitted = st.form_submit_button("Calculer LPT")

    # O(1): Run only after submit.
    if submitted:
        # O(n log n + n log m): Execute LPT solver.
        assignments, load_rows, metrics = solve_lpt(tasks, machine_count)

        # O(n log n): Sort assignments for easier reading in table.
        assignments_df = pd.DataFrame(assignments).sort_values(by=["Machine", "Debut", "Tache"]).reset_index(drop=True)
        # O(1): Show assignment table with gradients.
        render_styled_table(
            assignments_df,
            [("Duree", "YlOrBr"), ("Machine", "PuBu"), ("Fin", "Blues")],
            header_color="#0ea5a4",
        )

        # O(1): Add subtitle for machine loads.
        st.markdown("**Charges par machine**")
        # O(m): Build load DataFrame.
        loads_df = pd.DataFrame(load_rows)
        # O(1): Show load table with gradient.
        render_styled_table(loads_df, [("Charge", "GnBu")], header_color="#0f766e")

        # O(1): Show key metrics.
        col_a, col_b, col_c = st.columns(3)
        # O(1): Makespan metric.
        col_a.metric("Makespan", int(metrics["makespan"]))
        # O(1): Mean machine load metric.
        col_b.metric("Charge moyenne", f"{metrics['charge_moyenne']:.2f}")
        # O(1): Number of tasks metric.
        col_c.metric("Nombre de taches", int(metrics["nb_taches"]))


def render_edf_panel():
    # O(1): Section title for EDF module.
    st.subheader("EDF - Earliest Deadline First")
    # O(1): Explain objective for EDF.
    st.caption("Ordonnancement par deadline croissante pour limiter les retards.")

    # O(1): Default values for quick testing.
    default_durations = [3, 2, 4, 1, 2]
    # O(1): Default deadlines example.
    default_deadlines = [4, 6, 7, 8, 10]

    # O(1): Start EDF form.
    with st.form("form_edf"):
        # O(1): Number of tasks to input.
        task_count = int(st.number_input("Nombre de taches", min_value=1, max_value=20, value=5, step=1))
        # O(1): Input accumulator.
        tasks = []

        # O(n): Build one triple-input row per task.
        for index in range(task_count):
            # O(1): Three-column layout for id/duration/deadline.
            col_id, col_duration, col_deadline = st.columns([2, 1, 1])
            with col_id:
                # O(1): Task id input.
                task_id = st.text_input(
                    f"ID tache {index + 1}",
                    value=f"E{index + 1}",
                    key=f"edf_id_{index}",
                )
            with col_duration:
                # O(1): Suggested duration value.
                default_duration = default_durations[index] if index < len(default_durations) else 2
                # O(1): Duration input.
                duration = st.number_input(
                    f"Duree {index + 1}",
                    min_value=1,
                    value=int(default_duration),
                    step=1,
                    key=f"edf_duration_{index}",
                )
            with col_deadline:
                # O(1): Suggested deadline value.
                default_deadline = default_deadlines[index] if index < len(default_deadlines) else (index + 5)
                # O(1): Deadline input.
                deadline = st.number_input(
                    f"Deadline {index + 1}",
                    min_value=1,
                    value=int(default_deadline),
                    step=1,
                    key=f"edf_deadline_{index}",
                )

            # O(1): Save normalized EDF task.
            tasks.append(
                {
                    "id": task_id.strip() or f"E{index + 1}",
                    "duration": int(duration),
                    "deadline": int(deadline),
                }
            )

        # O(1): Submit button for EDF computation.
        submitted = st.form_submit_button("Calculer EDF")

    # O(1): Compute and render if submitted.
    if submitted:
        # O(n log n): Run EDF solver.
        schedule, metrics = solve_edf(tasks)
        # O(n): Convert rows to DataFrame.
        schedule_df = pd.DataFrame(schedule)

        # O(1): Render main EDF table.
        render_styled_table(
            schedule_df,
            [("Duree", "YlOrBr"), ("Deadline", "PuBuGn"), ("Retard", "Reds")],
            header_color="#2563eb",
        )

        # O(1): Display EDF KPIs.
        col_a, col_b, col_c, col_d = st.columns(4)
        # O(1): Average tardiness metric.
        col_a.metric("Retard moyen", f"{metrics['retard_moyen']:.2f}")
        # O(1): Maximum lateness metric.
        col_b.metric("Retard max", int(metrics["retard_max"]))
        # O(1): Number of delayed tasks metric.
        col_c.metric("Taches en retard", int(metrics["taches_retard"]))
        # O(1): Total schedule length metric.
        col_d.metric("Temps total", int(metrics["temps_total"]))


def render_johnson_panel():
    # O(1): Section title for Johnson module.
    st.subheader("Algorithme de Johnson (2 machines)")
    # O(1): Explain flow-shop constraint.
    st.caption("Ordonnancement flow-shop M1 -> M2 pour minimiser le makespan global.")

    # O(1): Default times for M1.
    default_m1 = [3, 8, 7, 5, 4]
    # O(1): Default times for M2.
    default_m2 = [6, 4, 5, 9, 3]

    # O(1): Start Johnson input form.
    with st.form("form_johnson"):
        # O(1): Number of jobs in the flow-shop.
        task_count = int(st.number_input("Nombre de taches", min_value=1, max_value=20, value=5, step=1))
        # O(1): Input collector.
        tasks = []

        # O(n): Build one row of inputs per job.
        for index in range(task_count):
            # O(1): Three columns for id, M1, M2 durations.
            col_id, col_m1, col_m2 = st.columns([2, 1, 1])
            with col_id:
                # O(1): Job id input.
                task_id = st.text_input(
                    f"ID tache {index + 1}",
                    value=f"P{index + 1}",
                    key=f"johnson_id_{index}",
                )
            with col_m1:
                # O(1): Suggested M1 value.
                value_m1 = default_m1[index] if index < len(default_m1) else 3
                # O(1): M1 processing time input.
                m1_duration = st.number_input(
                    f"M1 ({index + 1})",
                    min_value=1,
                    value=int(value_m1),
                    step=1,
                    key=f"johnson_m1_{index}",
                )
            with col_m2:
                # O(1): Suggested M2 value.
                value_m2 = default_m2[index] if index < len(default_m2) else 3
                # O(1): M2 processing time input.
                m2_duration = st.number_input(
                    f"M2 ({index + 1})",
                    min_value=1,
                    value=int(value_m2),
                    step=1,
                    key=f"johnson_m2_{index}",
                )

            # O(1): Save normalized Johnson job.
            tasks.append(
                {
                    "id": task_id.strip() or f"P{index + 1}",
                    "m1": int(m1_duration),
                    "m2": int(m2_duration),
                }
            )

        # O(1): Submit button for Johnson solver.
        submitted = st.form_submit_button("Calculer Johnson")

    # O(1): Execute solver when submitted.
    if submitted:
        # O(n^2): Run Johnson + simulation.
        rows, metrics = solve_johnson(tasks)
        # O(n): Convert to DataFrame.
        rows_df = pd.DataFrame(rows)

        # O(1): Display detailed Johnson timing table.
        render_styled_table(
            rows_df,
            [("Duree_M1", "YlOrBr"), ("Duree_M2", "YlGnBu"), ("Fin_M2", "Blues")],
            header_color="#0369a1",
        )

        # O(1): Display Johnson metrics.
        col_a, col_b, col_c = st.columns(3)
        # O(1): Makespan metric.
        col_a.metric("Makespan", int(metrics["makespan"]))
        # O(1): Idle time on M2 metric.
        col_b.metric("Inactivite M2", int(metrics["inactivite_m2"]))
        # O(1): Average flow metric.
        col_c.metric("Flux moyen", f"{metrics['flux_moyen']:.2f}")


def render_weighted_panel():
    # O(1): Section title for weighted scheduling module.
    st.subheader("Weighted Job Scheduling - Profit Maximum")
    # O(1): Explain optimization goal.
    st.caption("Selection de jobs non superposes pour maximiser le profit total.")

    # O(1): Defaults to demonstrate non-overlapping and overlapping cases.
    default_starts = [1, 2, 4, 6, 5, 7]
    # O(1): Defaults for end times.
    default_ends = [3, 5, 6, 7, 8, 9]
    # O(1): Defaults for profits.
    default_profits = [50, 20, 70, 60, 30, 65]

    # O(1): Open weighted-job input form.
    with st.form("form_weighted"):
        # O(1): Number of candidate jobs.
        job_count = int(st.number_input("Nombre de jobs", min_value=1, max_value=30, value=6, step=1))
        # O(1): Collector for all jobs.
        jobs = []

        # O(n): Build one row with four inputs per job.
        for index in range(job_count):
            # O(1): Four-column layout for id/start/end/profit.
            col_id, col_start, col_end, col_profit = st.columns([2, 1, 1, 1])
            with col_id:
                # O(1): Job id input.
                job_id = st.text_input(
                    f"ID job {index + 1}",
                    value=f"W{index + 1}",
                    key=f"weighted_id_{index}",
                )
            with col_start:
                # O(1): Suggested start time.
                value_start = default_starts[index] if index < len(default_starts) else index
                # O(1): Start input.
                start_time = st.number_input(
                    f"Debut {index + 1}",
                    min_value=0,
                    value=int(value_start),
                    step=1,
                    key=f"weighted_start_{index}",
                )
            with col_end:
                # O(1): Suggested end time.
                value_end = default_ends[index] if index < len(default_ends) else (index + 2)
                # O(1): End input.
                end_time = st.number_input(
                    f"Fin {index + 1}",
                    min_value=1,
                    value=int(value_end),
                    step=1,
                    key=f"weighted_end_{index}",
                )
            with col_profit:
                # O(1): Suggested profit.
                value_profit = default_profits[index] if index < len(default_profits) else 10
                # O(1): Profit input.
                profit = st.number_input(
                    f"Profit {index + 1}",
                    min_value=1,
                    value=int(value_profit),
                    step=1,
                    key=f"weighted_profit_{index}",
                )

            # O(1): Save normalized job object.
            jobs.append(
                {
                    "id": job_id.strip() or f"W{index + 1}",
                    "start": int(start_time),
                    "end": int(end_time),
                    "profit": int(profit),
                }
            )

        # O(1): Submit button for weighted DP solver.
        submitted = st.form_submit_button("Calculer Profit Maximum")

    # O(1): Process form only after submit.
    if submitted:
        # O(n): Validate interval coherence.
        invalid_jobs = [job["id"] for job in jobs if job["end"] <= job["start"]]

        # O(1): Block computation if invalid intervals exist.
        if invalid_jobs:
            # O(1): Show clear validation error.
            st.error("Chaque job doit verifier Fin > Debut. Jobs invalides: " + ", ".join(invalid_jobs))
            # O(1): Stop this render path after validation error.
            return

        # O(n log n): Run weighted interval scheduling DP.
        selected_rows, analysis_rows, metrics = solve_weighted_job_scheduling(jobs)

        # O(1): Subtitle for selected optimal jobs.
        st.markdown("**Jobs selectionnes (solution optimale)**")
        # O(n): Convert selected jobs to DataFrame.
        selected_df = pd.DataFrame(selected_rows)

        # O(1): Render selected jobs when solution is non-empty.
        if not selected_df.empty:
            # O(1): Display selected table with profit gradient.
            render_styled_table(selected_df, [("Profit", "Greens"), ("Fin", "Blues")], header_color="#15803d")
        else:
            # O(1): Show warning if no job selected.
            st.warning("Aucun job selectionne par la solution optimale.")

        # O(1): Subtitle for DP explanation table.
        st.markdown("**Trace de calcul (DP)**")
        # O(n): Convert analysis rows to DataFrame.
        analysis_df = pd.DataFrame(analysis_rows)
        # O(1): Display DP analysis table.
        render_styled_table(
            analysis_df,
            [("Profit", "YlOrBr"), ("DP_Optimal", "PuBu")],
            header_color="#1d4ed8",
        )

        # O(1): Display weighted scheduling KPIs.
        col_a, col_b, col_c = st.columns(3)
        # O(1): Maximum profit metric.
        col_a.metric("Profit maximum", int(metrics["profit_max"]))
        # O(1): Number of selected jobs metric.
        col_b.metric("Jobs selectionnes", int(metrics["jobs_selectionnes"]))
        # O(1): Horizon metric.
        col_c.metric("Horizon total", int(metrics["horizon"]))


def main():
    # O(1): Configure Streamlit page metadata and layout.
    st.set_page_config(page_title="Ordonnancement des taches", page_icon=":bar_chart:", layout="wide")

    # O(1): Main title of the web app.
    st.title("Application web - Algorithmes d'ordonnancement")
    # O(1): Intro caption to guide the user flow.
    st.caption("Choisissez un algorithme dans la barre laterale, saisissez les donnees puis lancez le calcul.")

    # O(1): Sidebar title for navigation.
    st.sidebar.title("Navigation")
    # O(1): Sidebar selector for the five algorithms.
    selected_algorithm = st.sidebar.selectbox(
        "Choisir un algorithme",
        [
            "SJF (Shortest Job First)",
            "LPT (Longest Processing Time - Multi-machines)",
            "EDF (Earliest Deadline First)",
            "Algorithme de Johnson (2 Machines)",
            "Weighted Job Scheduling (Profit Maximum)",
        ],
    )
    # O(1): Sidebar caption for better usability.
    st.sidebar.caption("Chaque module propose son formulaire, son tableau colore et ses metriques.")

    # O(1): Route to the SJF panel.
    if selected_algorithm == "SJF (Shortest Job First)":
        # O(1): Render SJF UI and outputs.
        render_sjf_panel()
    # O(1): Route to the LPT panel.
    elif selected_algorithm == "LPT (Longest Processing Time - Multi-machines)":
        # O(1): Render LPT UI and outputs.
        render_lpt_panel()
    # O(1): Route to the EDF panel.
    elif selected_algorithm == "EDF (Earliest Deadline First)":
        # O(1): Render EDF UI and outputs.
        render_edf_panel()
    # O(1): Route to the Johnson panel.
    elif selected_algorithm == "Algorithme de Johnson (2 Machines)":
        # O(1): Render Johnson UI and outputs.
        render_johnson_panel()
    # O(1): Route to weighted job scheduling panel.
    else:
        # O(1): Render weighted scheduling UI and outputs.
        render_weighted_panel()


if __name__ == "__main__":
    # O(1): Launch Streamlit app entry point.
    main()