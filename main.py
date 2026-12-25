import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector


class EmployeeManager:
	def connect_to_database(self):
		return mysql.connector.connect(
				host="localhost",
				database="employee_db",
				user="postgres",
				password="your_password"
		)

	def create_table(self):
		connection = self.connect_to_database()
		cursor = connection.cursor()

		try:
				cursor.execute("""
					CREATE TABLE IF NOT EXISTS employees (
							id INT AUTO_INCREMENT PRIMARY KEY,
							name VARCHAR(100),
							department VARCHAR(100),
							designation VARCHAR(100),
							salary DECIMAL(10, 2)
						)
				""")
				connection.commit()
		finally:
				cursor.close()
				connection.close()

	def add_employee(self, name, department, designation, salary):
		connection = self.connect_to_database()
		cursor = connection.cursor()

		try:
				cursor.execute(
					"""
					INSERT INTO employees (name, department, designation, salary)
					VALUES (%s, %s, %s, %s)
					""",
					(name, department, designation, salary)
				)
				connection.commit()
				print("Employee added.")
		finally:
				cursor.close()
				connection.close()

	def remove_employee(self, employee_id):
		connection = self.connect_to_database()
		cursor = connection.cursor()

		try:
				cursor.execute(
					"DELETE FROM employees WHERE id = %s",
					(employee_id,)
				)
				connection.commit()

				if cursor.rowcount == 0:
						print("Employee not found.")
				else:
						print("Employee removed.")
		finally:
				cursor.close()
				connection.close()

	def promote_employee(self, employee_id, new_designation, new_salary):
		connection = self.connect_to_database()
		cursor = connection.cursor()

		try:
				cursor.execute(
					"""
					UPDATE employees
					SET designation = %s, salary = %s
					WHERE id = %s
					""",
					(new_designation, new_salary, employee_id)
				)
				connection.commit()

				if cursor.rowcount == 0:
						print("Employee not found.")
				else:
						print("Employee promoted.")
		finally:
				cursor.close()
				connection.close()

	def display_employees(self):
		connection = self.connect_to_database()
		cursor = connection.cursor()

		try:
			cursor.execute("SELECT * FROM employees")
			employees = cursor.fetchall()

			for employee in employees:
				print(employee)
		finally:
				cursor.close()
				connection.close()

def start_frontend(employee_manager):
	root = tk.Tk()
	root.title("Employee Management")
	root.geometry("750x450")

	fields = {}
	field_names = ["Employee ID", "Name", "Department", "Designation", "Salary"]

	for row, name in enumerate(field_names):
		tk.Label(root, text=name).grid(row=row, column=0, padx=8, pady=5, sticky="w")
		entry = tk.Entry(root)
		entry.grid(row=row, column=1, padx=8, pady=5)
		fields[name] = entry

	columns = ("id", "name", "department", "designation", "salary")
	table = ttk.Treeview(root, columns=columns, show="headings")

	for column in columns:
		table.heading(column, text=column.title())
		table.column(column, width=125)

	table.grid(row=0, column=2, rowspan=7, padx=10, pady=10)

	def refresh_table():
		for item in table.get_children():
				table.delete(item)

		connection = employee_manager.connect_to_database()
		cursor = connection.cursor()
		try:
			cursor.execute(
				"SELECT id, name, department, designation, salary FROM employees"
			)
			for employee in cursor.fetchall():
				table.insert("", "end", values=employee)
		finally:
			cursor.close()
			connection.close()

	def add_from_form():
		try:
			employee_manager.add_employee(
				fields["Name"].get(),
				fields["Department"].get(),
				fields["Designation"].get(),
				float(fields["Salary"].get())
			)
			refresh_table()
			messagebox.showinfo("Success", "Employee added.")
		except ValueError:
				messagebox.showerror("Input error", "Enter a valid salary.")

	def remove_from_form():
		try:
			employee_id = int(fields["Employee ID"].get())
			employee_manager.remove_employee(employee_id)
			refresh_table()
		except ValueError:
			messagebox.showerror("Input error", "Enter a valid employee ID.")

	def promote_from_form():
		try:
			employee_id = int(fields["Employee ID"].get())
			salary = float(fields["Salary"].get())
			employee_manager.promote_employee(
				employee_id,
				fields["Designation"].get(),
				salary
			)
			refresh_table()
		except ValueError:
			messagebox.showerror(
					"Input error", "Enter a valid employee ID and salary."
			)

	tk.Button(root, text="Add Employee", command=add_from_form).grid(
			row=5, column=0, padx=8, pady=5
	)
	tk.Button(root, text="Remove Employee", command=remove_from_form).grid(
			row=5, column=1, padx=8, pady=5
	)
	tk.Button(root, text="Promote Employee", command=promote_from_form).grid(
			row=6, column=0, padx=8, pady=5
	)
	tk.Button(root, text="Refresh List", command=refresh_table).grid(
			row=6, column=1, padx=8, pady=5
	)

	refresh_table()
	root.mainloop()


if __name__ == "__main__":
	employee_manager = EmployeeManager()
	employee_manager.create_table()
	start_frontend(employee_manager)